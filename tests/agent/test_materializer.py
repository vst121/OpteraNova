import pytest
from opteranova.agent import ExtractionMaterializer, ExtractionOutput

def test_materializer_converts_valid_entity_output():
    result = ExtractionMaterializer().materialize(ExtractionOutput(entities=[{
        "id": "entity_1", "canonical_type": "organization", "name": "Example",
        "created_at": "2026-01-01T00:00:00Z", "updated_at": "2026-01-01T00:00:00Z",
    }]))
    assert result.entities[0].canonical_type == "organization"

def test_materializer_rejects_malformed_provider_output():
    with pytest.raises(ValueError, match="Invalid structured"):
        ExtractionMaterializer().materialize(ExtractionOutput(entities=[{"id": "missing-fields"}]))
