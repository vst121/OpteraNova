from .model import StructuredModelClient
from .models import ExtractionInput, ExtractionOutput
from .ontology_context import OntologyContext
from .output_validator import ExtractionOutputValidator
from .chunking import SourceChunker

class ExtractionCoordinator:
    """Provider-neutral first extraction slice; persistence remains application-owned."""
    def __init__(self, model: StructuredModelClient, chunker: SourceChunker | None = None) -> None:
        self._model = model
        self._chunker = chunker or SourceChunker()

    def extract(self, request: ExtractionInput) -> ExtractionOutput:
        contexts = list(request.source_contexts)
        known = {item.source_id for item in contexts}
        for source in request.sources:
            if source.id not in known:
                contexts.append(self._chunker.chunk(source))
        schema = OntologyContext(request.ontology).prompt_schema()
        chunks = [chunk.content for context in contexts for chunk in context.chunks]
        input_text = "\n\n--- SOURCE CHUNK ---\n\n".join(chunks)
        system_instruction = (
            "Extract only evidence-backed business knowledge. "
            "Use only the supplied ontology schema. Preserve uncertainty and do not invent facts. "
            "Every entity, relationship, assertion, evidence, and knowledge gap must have a unique ID. "
            "Do not repeat records. Use the exact structured output field names. "
            "Only return claims supported by the supplied source chunks.\n"
            f"Ontology schema: {schema}"
        )
        if not input_text:
            return ExtractionOutput()
        output = self._model.generate(system_instruction=system_instruction, input_text=input_text, output_schema=ExtractionOutput)
        ExtractionOutputValidator().validate(output, OntologyContext(request.ontology))
        return output
