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
    )
    ExtractionOutputValidator().validate(output, OntologyContext(ontology))
