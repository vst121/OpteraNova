
from pathlib import Path
from datetime import datetime, timezone

import pytest

from opteranova.ontology.loader import load_ontology
from opteranova.ontology.models import (
    AttributeDefinition,
    AttributeType,
    EntityDefinition,
    Assertion,
    AssertionObject,
    EpistemicStatus,
    PredicateType,
)
from opteranova.ontology.validator import (
    validate_ontology,
    validate_assertions,
) 

@pytest.fixture
def ontology():
    project_root = Path(__file__).resolve().parents[2]
    core_dir = project_root / "ontology" / "core"

    return load_ontology(core_dir)


def test_valid_ontology_passes_validation(ontology):
    validate_ontology(ontology)


def test_unknown_entity_domain_is_rejected(ontology):
    entity = ontology.entities[0].model_copy(
        update={"domain": "unknown_domain"}
    )

    invalid_ontology = ontology.model_copy(
        update={
            "entities": [
                entity,
                *ontology.entities[1:],
            ]
        }
    )

    with pytest.raises(ValueError, match="unknown domain"):
        validate_ontology(invalid_ontology)


def test_unknown_relationship_domain_is_rejected(ontology):
    relationship = ontology.relationships[0].model_copy(
        update={"domain": "unknown_domain"}
    )

    invalid_ontology = ontology.model_copy(
        update={
            "relationships": [
                relationship,
                *ontology.relationships[1:],
            ]
        }
    )

    with pytest.raises(ValueError, match="unknown domain"):
        validate_ontology(invalid_ontology)


def test_unknown_relationship_source_is_rejected(ontology):
    relationship = ontology.relationships[0].model_copy(
        update={"source": "unknown_entity"}
    )

    invalid_ontology = ontology.model_copy(
        update={
            "relationships": [
                relationship,
                *ontology.relationships[1:],
            ]
        }
    )

    with pytest.raises(ValueError, match="unknown source"):
        validate_ontology(invalid_ontology)


def test_duplicate_entity_ids_are_rejected(ontology):
    duplicated_entity = ontology.entities[0]

    invalid_ontology = ontology.model_copy(
        update={
            "entities": [
                *ontology.entities,
                duplicated_entity,
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="Duplicate entity IDs",
    ):
        validate_ontology(invalid_ontology)


def test_duplicate_attribute_ids_are_rejected(ontology):
    entity = EntityDefinition(
        id="test_entity",
        name="Test Entity",
        domain=ontology.domains[0].id,
        description="Entity used for validation testing.",
        attributes=[
            AttributeDefinition(
                id="name",
                type=AttributeType.STRING,
            ),
            AttributeDefinition(
                id="name",
                type=AttributeType.STRING,
            ),
        ],
    )

    invalid_ontology = ontology.model_copy(
        update={
            "entities": [
                entity,
                *ontology.entities,
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="duplicate attributes",
    ):
        validate_ontology(invalid_ontology)


def create_assertion(**overrides):
    now = datetime.now(timezone.utc)

    data = {
        "id": "assertion_001",
        "subject_id": "company_001",
        "subject_type": "organization",
        "predicate": "has_unit",
        "predicate_type": PredicateType.RELATIONSHIP,
        "object": AssertionObject(
            type="business_unit",
            value="business_unit_001",
        ),
        "epistemic_status": EpistemicStatus.CONFIRMED,
        "created_at": now,
        "updated_at": now,
    }

    data.update(overrides)
    return Assertion(**data)


def test_valid_relationship_assertion_passes(ontology):
    assertion = create_assertion()

    validate_assertions(ontology, [assertion])


def test_unknown_relationship_predicate_is_rejected(ontology):
    assertion = create_assertion(
        predicate="unknown_relationship"
    )

    with pytest.raises(
        ValueError,
        match="unknown relationship predicate",
    ):
        validate_assertions(ontology, [assertion])


def test_incompatible_relationship_source_is_rejected(ontology):
    assertion = create_assertion(
        subject_type="activity",
    )

    with pytest.raises(
        ValueError,
        match="incompatible subject type",
    ):
        validate_assertions(ontology, [assertion])


def test_incompatible_relationship_target_is_rejected(ontology):
    assertion = create_assertion(
        object=AssertionObject(
            type="system",
            value="system_001",
        )
    )

    with pytest.raises(
        ValueError,
        match="incompatible object type",
    ):
        validate_assertions(ontology, [assertion])


def test_valid_attribute_assertion_passes(ontology):
    assertion = create_assertion(
        predicate="name",
        predicate_type=PredicateType.ATTRIBUTE,
        object=AssertionObject(
            type="string",
            value="Caterpillar Energy Solutions",
        ),
    )

    validate_assertions(ontology, [assertion])


def test_unknown_attribute_predicate_is_rejected(ontology):
    assertion = create_assertion(
        predicate="unknown_attribute",
        predicate_type=PredicateType.ATTRIBUTE,
        object=AssertionObject(
            type="string",
            value="Some value",
        ),
    )

    with pytest.raises(
        ValueError,
        match="unknown attribute",
    ):
        validate_assertions(ontology, [assertion])


def test_knowledge_gap_is_valid_ontology_entity(ontology):
    entity = next(
        item for item in ontology.entities
        if item.id == "knowledge_gap"
    )

    assert entity.domain == "evidence_knowledge"


def test_knowledge_gap_relationship_is_valid(ontology):
    relationship = next(
        item for item in ontology.relationships
        if item.id == "knowledge_gap_concerns"
    )

    assert relationship.source == "knowledge_gap"
    assert relationship.target == "organization"
