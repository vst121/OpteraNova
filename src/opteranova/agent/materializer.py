from datetime import UTC, datetime
from opteranova.agent_boundary import ExtractionResult
from opteranova.knowledge_graph.models import CompanyEntity, CompanyRelationship
from opteranova.ontology.models import Assertion, Evidence, KnowledgeGap
from .models import ExtractionOutput

class ExtractionMaterializer:
    """Convert provider-shaped dictionaries into domain models, without persistence."""
    def materialize(self, output: ExtractionOutput) -> ExtractionResult:
        try:
            now = datetime.now(UTC)
            return ExtractionResult(
                entities=[CompanyEntity.model_validate({**item.model_dump(), "created_at": now, "updated_at": now}) for item in output.entities],
                relationships=[CompanyRelationship.model_validate({**item.model_dump(), "created_at": now}) for item in output.relationships],
                assertions=[Assertion.model_validate({"id": item.id, "subject_id": item.subject_id, "subject_type": item.subject_type, "predicate": item.predicate, "predicate_type": item.predicate_type, "object": {"type": item.object_type, "value": item.object_value}, "epistemic_status": item.epistemic_status, "confidence": item.confidence, "evidence_ids": item.evidence_ids, "created_at": now, "updated_at": now}) for item in output.assertions],
                evidence=[Evidence.model_validate(item.model_dump()) for item in output.evidence],
                knowledge_gaps=[KnowledgeGap.model_validate({**item.model_dump(), "created_at": now, "updated_at": now}) for item in output.knowledge_gaps],
            )
        except Exception as exc:
            raise ValueError(f"Invalid structured extraction output: {exc}") from exc
