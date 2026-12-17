from datetime import UTC, datetime
from opteranova.agent import ExtractionCoordinator, ExtractionInput, ExtractionOutput, FakeStructuredModel
from opteranova.ingestion.models import SourceContent, SourceType

def test_coordinator_repairs_invalid_output_with_feedback(ontology):
    evidence = {"id": "e1", "source_id": "s1", "source_type": "website", "source_reference": "https://example.com", "content": "supported", "retrieved_at": "2026-01-01T00:00:00Z"}
    invalid = ExtractionOutput(entities=[{"id": "activity", "canonical_type": "activity", "name": "A"}, {"id": "org", "canonical_type": "organization", "name": "O"}], relationships=[{"id": "r", "canonical_type": "offers_product", "source_entity_id": "activity", "target_entity_id": "org"}], evidence=[evidence])
    valid = ExtractionOutput(entities=[{"id": "org", "canonical_type": "organization", "name": "O"}, {"id": "product", "canonical_type": "product", "name": "P"}], relationships=[{"id": "r", "canonical_type": "offers_product", "source_entity_id": "org", "target_entity_id": "product"}], evidence=[evidence])
    model = FakeStructuredModel([invalid, valid])
    source = SourceContent(id="s1", assessment_id="a1", source_type=SourceType.WEBSITE, source_reference="https://example.com", content="A company", retrieved_at=datetime.now(UTC))
    result = ExtractionCoordinator(model).extract(ExtractionInput(assessment_id="a1", ontology=ontology, sources=[source]))
    assert result.relationships[0].target_entity_id == "product"
    assert len(model.calls) == 2
    assert "Previous output failed validation" in model.calls[1]["system_instruction"]
