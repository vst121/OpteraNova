import pytest

from opteranova.agent import OntologyContext

def test_ontology_context_exposes_actual_canonical_schema(ontology):
    context = OntologyContext(ontology)
    assert "organization" in context.entity_types
    assert "uses_system" in context.relationship_types
    assert context.relationship_constraint("uses_system") == ("activity", "system")
    assert context.attributes_for("organization")["name"] == "string"

def test_ontology_context_rejects_unknown_concepts(ontology):
    context = OntologyContext(ontology)
    with pytest.raises(ValueError, match="Unknown entity"):
        context.attributes_for("unsupported")
    with pytest.raises(ValueError, match="Unknown relationship"):
        context.relationship_constraint("unsupported")

def test_prompt_schema_contains_ontology_version_and_constraints(ontology):
    schema = OntologyContext(ontology).prompt_schema()
    assert schema["ontology_id"] == "opteranova.business"
    assert schema["ontology_version"] == "0.1.0"
    assert any(item["id"] == "offers_product" for item in schema["relationships"])
