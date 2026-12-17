from datetime import UTC, datetime
from opteranova.agent_boundary import ExtractionResult
from opteranova.knowledge_graph.models import CompanyEntity, CompanyRelationship
from opteranova.ontology.models import Assertion, Evidence, KnowledgeGap
from opteranova.agent.identity import EntityIdentityResolver
from .models import ExtractionOutput

class ExtractionMaterializer:
    """Convert provider-shaped dictionaries into domain models, without persistence."""
    def materialize(self, output: ExtractionOutput, assessment_id: str | None = None, existing_entities: list[CompanyEntity] | None = None) -> ExtractionResult:
        try:
            now = datetime.now(UTC)
            prefix = f"{assessment_id}:" if assessment_id else ""
            resolver = EntityIdentityResolver()
            entity_ids = {}
            for item in output.entities:
                candidate = CompanyEntity.model_validate({**item.model_dump(), "id": item.id, "created_at": now, "updated_at": now})
                match = resolver.resolve(candidate, existing_entities or [])
                entity_ids[item.id] = match.existing_id or f"{prefix}{item.id}"
            return ExtractionResult(
                entities=[CompanyEntity.model_validate({**item.model_dump(), "id": entity_ids[item.id], "created_at": now, "updated_at": now}) for item in output.entities],
                relationships=[CompanyRelationship.model_validate({**item.model_dump(), "id": f"{prefix}{item.id}", "source_entity_id": entity_ids.get(item.source_entity_id, item.source_entity_id), "target_entity_id": entity_ids.get(item.target_entity_id, item.target_entity_id), "created_at": now}) for item in output.relationships],
                assertions=[Assertion.model_validate({"id": f"{prefix}{item.id}", "subject_id": entity_ids.get(item.subject_id, item.subject_id), "subject_type": item.subject_type, "predicate": item.predicate, "predicate_type": item.predicate_type, "object": {"type": item.object_type, "value": entity_ids.get(item.object_value, item.object_value) if isinstance(item.object_value, str) else item.object_value}, "epistemic_status": item.epistemic_status, "confidence": item.confidence, "evidence_ids": item.evidence_ids, "created_at": now, "updated_at": now}) for item in output.assertions],
                evidence=[Evidence.model_validate(item.model_dump()) for item in output.evidence],
                knowledge_gaps=[KnowledgeGap.model_validate({**item.model_dump(), "created_at": now, "updated_at": now}) for item in output.knowledge_gaps],
            )
        except Exception as exc:
            raise ValueError(f"Invalid structured extraction output: {exc}") from exc
