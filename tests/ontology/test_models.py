
import pytest
from pydantic import ValidationError

from opteranova.ontology.models import (
    AttributeDefinition,
    AttributeType,
    Cardinality,
    DomainDefinition,
    EntityDefinition,
    RelationshipDefinition,
)


def test_valid_domain_definition():
    domain = DomainDefinition(
        id="organization",
        name="Organization",
        description="Organizational concepts.",
    )

    assert domain.id == "organization"


def test_valid_entity_definition():
    entity = EntityDefinition(
        id="organization",
        name="Organization",
        domain="organization",
        description="A legal or operational organization.",
        attributes=[
            AttributeDefinition(
                id="name",
                type=AttributeType.STRING,
                required=True,
            )
        ],
    )

    assert entity.attributes[0].id == "name"
    assert entity.attributes[0].required is True


def test_valid_relationship_definition():
    relationship = RelationshipDefinition(
        id="has_unit",
        name="Has Unit",
        domain="organization",
        source="organization",
        target="business_unit",
        cardinality=Cardinality.ONE_TO_MANY,
        description="An organization contains business units.",
    )

    assert relationship.source == "organization"
    assert relationship.target == "business_unit"


def test_entity_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        EntityDefinition(
            id="organization",
            name="Organization",
            domain="organization",
            description="Test organization.",
            unexpected_field="not allowed",
        )


def test_invalid_attribute_type_is_rejected():
    with pytest.raises(ValidationError):
        AttributeDefinition(
            id="name",
            type="unsupported",
        )
