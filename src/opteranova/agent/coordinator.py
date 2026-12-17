from .model import StructuredModelClient
from .models import ExtractionInput, ExtractionOutput
from .ontology_context import OntologyContext
from .output_validator import ExtractionOutputValidator
from .chunking import SourceChunker

class ExtractionCoordinator:
    """Provider-neutral first extraction slice; persistence remains application-owned."""
    def __init__(self, model: StructuredModelClient, chunker: SourceChunker | None = None, max_repairs: int = 1) -> None:
        self._model, self._max_repairs = model, max_repairs
        self._chunker = chunker or SourceChunker()

    def extract(self, request: ExtractionInput) -> ExtractionOutput:
        contexts = list(request.source_contexts)
        known = {item.source_id for item in contexts}
        for source in request.sources:
            if source.id not in known:
                contexts.append(self._chunker.chunk(source))
        schema = OntologyContext(request.ontology).prompt_schema()
        chunks = [f"[SOURCE_ID={chunk.source_id}] [SOURCE_REFERENCE={chunk.source_reference}] [LOCATION={chunk.location or 'unspecified'}]\n{chunk.content}" for context in contexts for chunk in context.chunks]
        input_text = "\n\n--- SOURCE CHUNK ---\n\n".join(chunks)
        system_instruction = (
            "Extract only evidence-backed business knowledge. "
            "Use only the supplied ontology schema. Preserve uncertainty and do not invent facts. "
            "Every entity, relationship, assertion, evidence, and knowledge gap must have a unique ID. "
            "Do not repeat records. Use the exact structured output field names. "
            "Only return claims supported by the supplied source chunks.\n"
            "For every Evidence record, source_id must be copied exactly from a SOURCE_ID marker and source_reference must be copied exactly from its SOURCE_REFERENCE marker.\n"
            f"Ontology schema: {schema}"
        )
        if not input_text:
            return ExtractionOutput()
        feedback = ""
        for attempt in range(self._max_repairs + 1):
            try:
                output = self._model.generate(system_instruction=system_instruction + feedback, input_text=input_text, output_schema=ExtractionOutput)
                ExtractionOutputValidator().validate(output, OntologyContext(request.ontology))
                sources_by_id = {source.id: source for source in request.sources}
                context_by_id = {context.source_id: context for context in contexts}
                normalized_evidence = []
                for evidence in output.evidence:
                    source = sources_by_id.get(evidence.source_id)
                    context = context_by_id.get(evidence.source_id)
                    if source is None:
                        raise ValueError(f"Evidence '{evidence.id}' references unknown source_id '{evidence.source_id}'.")
                    if context and evidence.location and not any(chunk.location == evidence.location for chunk in context.chunks):
                        raise ValueError(f"Evidence '{evidence.id}' uses an unknown location '{evidence.location}'.")
                    normalized_evidence.append(evidence.model_copy(update={"source_type": source.source_type.value, "source_reference": source.source_reference}))
                output = output.model_copy(update={"evidence": normalized_evidence})
                return output
            except ValueError as exc:
                if attempt >= self._max_repairs:
                    raise
                feedback = f"\nPrevious output failed validation. Correct these issues and return the complete output again:\n{exc}\n"
        raise RuntimeError("Extraction repair loop terminated unexpectedly")
