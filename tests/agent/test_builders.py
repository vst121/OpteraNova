from datetime import UTC, datetime

from opteranova.agent import AssertionBuilder, EvidenceBuilder
from opteranova.ingestion.models import SourceType
from opteranova.agent.source_context import SourceChunk
from opteranova.ontology.models import EpistemicStatus, PredicateType

def test_evidence_builder_preserves_chunk_provenance():
    chunk = SourceChunk(id="chunk_1", source_id="source_1", assessment_id="assessment_1", source_type=SourceType.DOCUMENT,
        source_reference="document:brief.txt", content="A supported passage", location="page 2", retrieved_at=datetime.now(UTC))
    evidence = EvidenceBuilder.from_chunk(chunk, "evidence_1")
    assert evidence.source_id == "source_1"
    assert evidence.location == "page 2"
    assert evidence.content_hash is not None

def test_assertion_builder_deduplicates_evidence_and_preserves_uncertainty():
    assertion = AssertionBuilder.build(subject_id="entity_1", subject_type="organization", predicate="industry",
        predicate_type=PredicateType.ATTRIBUTE, object_type="string", object_value="manufacturing",
        evidence_ids=["evidence_1", "evidence_1"], epistemic_status=EpistemicStatus.INFERRED,
        confidence=0.7, assertion_id="assertion_1")
    assert assertion.evidence_ids == ["evidence_1"]
    assert assertion.epistemic_status == EpistemicStatus.INFERRED
    assert assertion.confidence == 0.7
