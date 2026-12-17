import pytest
from opteranova.agent import ExtractionOutput, ExtractionOutputValidator, OntologyContext

def test_output_validator_rejects_incompatible_relationship(ontology):
    output = ExtractionOutput(
        entities=[
            {"id": "org", "canonical_type": "organization", "name": "Org"},
            {"id": "activity", "canonical_type": "activity", "name": "Activity"},
        ],
        relationships=[{"id": "rel", "canonical_type": "offers_product", "source_entity_id": "activity", "target_entity_id": "org"}],
    )
    with pytest.raises(ValueError, match="expects organization->product"):
        ExtractionOutputValidator().validate(output, OntologyContext(ontology))

def test_output_validator_accepts_valid_relationship(ontology):
    output = ExtractionOutput(
        entities=[
            {"id": "org", "canonical_type": "organization", "name": "Org"},
            {"id": "product", "canonical_type": "product", "name": "Product"},
        ],
        relationships=[{"id": "rel", "canonical_type": "offers_product", "source_entity_id": "org", "target_entity_id": "product"}],
        evidence=[{"id": "e1", "source_id": "s1", "source_type": "website", "source_reference": "https://example.com", "content": "supported", "retrieved_at": "2026-01-01T00:00:00Z"}],
    )
    ExtractionOutputValidator().validate(output, OntologyContext(ontology))
