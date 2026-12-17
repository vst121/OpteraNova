import pytest
from opteranova.agent import ExtractionMaterializer, ExtractionOutput

def test_materializer_converts_valid_entity_output():
    result = ExtractionMaterializer().materialize(ExtractionOutput(entities=[{
        "id": "entity_1", "canonical_type": "organization", "name": "Example",
    }]))
    assert result.entities[0].canonical_type == "organization"

def test_materializer_rejects_malformed_provider_output():
    with pytest.raises(ValueError):
        ExtractionMaterializer().materialize(ExtractionOutput(entities=[{"id": "missing-fields"}]))
