from datetime import UTC, datetime

from opteranova.agent import ExtractionCoordinator, ExtractionInput, ExtractionOutput, FakeStructuredModel
from opteranova.ingestion.models import SourceContent, SourceType

def test_coordinator_chunks_sources_and_passes_ontology_to_model(ontology):
    source = SourceContent(id="source_1", assessment_id="assessment_1", source_type=SourceType.WEBSITE,
        source_reference="https://example.com", content="The company provides industrial services.", retrieved_at=datetime.now(UTC))
    model = FakeStructuredModel(ExtractionOutput(entities=[{"id": "candidate_1", "canonical_type": "organization", "name": "Example"}]))
    result = ExtractionCoordinator(model).extract(ExtractionInput(assessment_id="assessment_1", ontology=ontology, sources=[source]))
    assert result.entities[0].id == "candidate_1"
    assert "opteranova.business" in model.calls[0]["system_instruction"]
    assert "industrial services" in model.calls[0]["input_text"]

def test_coordinator_returns_empty_output_without_sources(ontology):
    model = FakeStructuredModel(ExtractionOutput())
    result = ExtractionCoordinator(model).extract(ExtractionInput(assessment_id="assessment_1", ontology=ontology))
    assert result == ExtractionOutput()
    assert model.calls == []
