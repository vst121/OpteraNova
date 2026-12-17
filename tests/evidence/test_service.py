from datetime import UTC, datetime

from opteranova.evidence import EvidenceService, InMemoryEvidenceRepository
from opteranova.ontology.models import Evidence


def test_evidence_is_persisted_with_source_location():
    evidence = Evidence(
        id="evidence_1", source_id="assessment:a1:source_1",
        source_type="document", source_reference="brief.pdf",
        location="page 2", content="A supported passage",
        retrieved_at=datetime.now(UTC),
    )
    service = EvidenceService(InMemoryEvidenceRepository())
    service.save(evidence)

    assert service.get_by_id("evidence_1") == evidence
    assert service.get_by_assessment_id("a1") == [evidence]
    assert service.get_by_assessment_id("a2") == []
