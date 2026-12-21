"""Convert provider-facing extraction candidates into domain records."""
from datetime import UTC, datetime

from opteranova.agent.models import ExtractionOutput
from opteranova.agent_boundary import ExtractionResult
from opteranova.knowledge_graph.models import CompanyEntity, CompanyRelationship
from opteranova.ontology.models import Assertion, AssertionObject, Evidence, KnowledgeGap


def to_extraction_result(output: ExtractionOutput) -> ExtractionResult:
    now = datetime.now(UTC)
    return ExtractionResult(
        entities=[CompanyEntity(**item.model_dump(), created_at=now, updated_at=now) for item in output.entities],
        relationships=[CompanyRelationship(**item.model_dump(), created_at=now) for item in output.relationships],
        evidence=[Evidence(**item.model_dump()) for item in output.evidence],
        assertions=[
            Assertion(
                id=item.id,
                subject_id=item.subject_id,
                subject_type=item.subject_type,
                predicate=item.predicate,
                predicate_type=item.predicate_type,
                object=AssertionObject(type=item.object_type, value=item.object_value),
                epistemic_status=item.epistemic_status,
                confidence=item.confidence,
                evidence_ids=item.evidence_ids,
                created_at=now,
                updated_at=now,
            )
            for item in output.assertions
        ],
        knowledge_gaps=[KnowledgeGap(**item.model_dump(), created_at=now, updated_at=now) for item in output.knowledge_gaps],
    )
