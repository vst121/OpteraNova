from datetime import UTC, datetime

from opteranova.agent import ExtractionInput, ExtractionOutput, FakeStructuredModel
from opteranova.ingestion.models import SourceContent, SourceType

def test_fake_model_returns_deterministic_structured_output(ontology):
    response = ExtractionOutput(entities=[{"id": "candidate_1", "canonical_type": "organization", "name": "Example"}], evidence=[{"id": "e1", "source_id": "s1", "source_type": "website", "source_reference": "https://example.com", "content": "supported", "retrieved_at": "2026-01-01T00:00:00Z"}])
    model = FakeStructuredModel(response)
    result = model.generate(system_instruction="extract", input_text="company text", output_schema=ExtractionOutput)
    assert result == response
    assert len(model.calls) == 1
    assert model.calls[0]["input_text"] == "company text"

def test_extraction_input_preserves_assessment_and_source_context(ontology):
    source = SourceContent(id="source_1", assessment_id="assessment_1", source_type=SourceType.WEBSITE,
        source_reference="https://example.com", content="Company content", retrieved_at=datetime.now(UTC))
    request = ExtractionInput(assessment_id="assessment_1", ontology=ontology, sources=[source])
    assert request.assessment_id == source.assessment_id
    assert request.sources[0].source_reference == "https://example.com"
