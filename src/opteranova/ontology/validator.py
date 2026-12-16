
from collections import Counter

from opteranova.ontology.models import OntologyDefinition

from opteranova.ontology.models import (
    Assertion,
    AttributeType,
    OntologyDefinition,
    PredicateType,
)


def _find_duplicates(values: list[str]) -> list[str]:
    return [
        value
        for value, count in Counter(values).items()
        if count > 1
    ]


def validate_ontology(ontology: OntologyDefinition) -> None:
    errors: list[str] = []

    # Collect identifiers from all ontology components.
    identifiers = {
        "domain": [item.id for item in ontology.domains],
        "entity": [item.id for item in ontology.entities],
        "relationship": [
            item.id for item in ontology.relationships
        ],
    }

    # Check duplicate identifiers within each category.
    for category, values in identifiers.items():
        duplicates = _find_duplicates(values)

        if duplicates:
            errors.append(
                f"Duplicate {category} IDs: {duplicates}"
            )


    domain_ids = set(identifiers["domain"])
    entity_ids = set(identifiers["entity"])

    # Check metadata domain references.
    for domain_id in ontology.metadata.domains:
        if domain_id not in domain_ids:
            errors.append(
                f"Unknown metadata domain: {domain_id}"
            )

    # Check entity definitions.
    for entity in ontology.entities:
        if entity.domain not in domain_ids:
            errors.append(
                f"Entity '{entity.id}' references "
                f"unknown domain '{entity.domain}'"
            )

        attribute_ids = [
            attribute.id for attribute in entity.attributes
        ]

        duplicates = _find_duplicates(attribute_ids)

        if duplicates:
            errors.append(
                f"Entity '{entity.id}' has duplicate "
                f"attributes: {duplicates}"
            )

    # Check relationship definitions.
    for relationship in ontology.relationships:
        if relationship.domain not in domain_ids:
            errors.append(
                f"Relationship '{relationship.id}' "
                f"references unknown domain "
                f"'{relationship.domain}'"
            )

        if relationship.source not in entity_ids:
            errors.append(
                f"Relationship '{relationship.id}' "
                f"has unknown source "
                f"'{relationship.source}'"
            )

        if relationship.target not in entity_ids:
            errors.append(
                f"Relationship '{relationship.id}' "
                f"has unknown target "
                f"'{relationship.target}'"
            )

    if errors:
        raise ValueError(
            "Ontology validation failed:\n- "
            + "\n- ".join(errors)
        )


def _matches_attribute_type(value: object, attribute_type: str) -> bool:
    if attribute_type == AttributeType.STRING.value:
        return isinstance(value, str)

    if attribute_type == AttributeType.INTEGER.value:
        return type(value) is int

    if attribute_type == AttributeType.FLOAT.value:
        return type(value) in (int, float)

    if attribute_type == AttributeType.BOOLEAN.value:
        return type(value) is bool

    if attribute_type == AttributeType.DATETIME.value:
        return isinstance(value, datetime)

    return False


def validate_assertions(
    ontology: OntologyDefinition,
    assertions: list[Assertion],
) -> None:
    errors: list[str] = []

    entities_by_id = {
        entity.id: entity
        for entity in ontology.entities
    }

    relationships_by_id = {
        relationship.id: relationship
        for relationship in ontology.relationships
    }

    assertion_ids = [item.id for item in assertions]
    duplicate_ids = _find_duplicates(assertion_ids)

    if duplicate_ids:
        errors.append(
            f"Duplicate assertion IDs: {duplicate_ids}"
        )

    for assertion in assertions:
        subject = entities_by_id.get(assertion.subject_type)

        if subject is None:
            errors.append(
                f"Assertion '{assertion.id}' references "
                f"unknown subject type '{assertion.subject_type}'"
            )
            continue

        if assertion.predicate_type == PredicateType.RELATIONSHIP:
            relationship = relationships_by_id.get(
                assertion.predicate
            )

            if relationship is None:
                errors.append(
                    f"Assertion '{assertion.id}' references "
                    f"unknown relationship predicate "
                    f"'{assertion.predicate}'"
                )
                continue

            if relationship.source != assertion.subject_type:
                errors.append(
                    f"Assertion '{assertion.id}' has incompatible "
                    f"subject type '{assertion.subject_type}' "
                    f"for relationship '{assertion.predicate}'"
                )

            if relationship.target != assertion.object.type:
                errors.append(
                    f"Assertion '{assertion.id}' has incompatible "
                    f"object type '{assertion.object.type}' "
                    f"for relationship '{assertion.predicate}'. "
                    f"Expected '{relationship.target}'"
                )

            if not isinstance(assertion.object.value, str):
                errors.append(
                    f"Assertion '{assertion.id}' must use a string "
                    f"object value for relationship references"
                )

        elif assertion.predicate_type == PredicateType.ATTRIBUTE:
            attribute = next(
                (
                    item
                    for item in subject.attributes
                    if item.id == assertion.predicate
                ),
                None,
            )

            if attribute is None:
                errors.append(
                    f"Assertion '{assertion.id}' references "
                    f"unknown attribute '{assertion.predicate}' "
                    f"for entity '{assertion.subject_type}'"
                )
                continue

            expected_type = attribute.type.value

            if assertion.object.type != expected_type:
                errors.append(
                    f"Assertion '{assertion.id}' has incompatible "
                    f"attribute object type '{assertion.object.type}'. "
                    f"Expected '{expected_type}'"
                )
                continue

            if not _matches_attribute_type(
                assertion.object.value,
                expected_type,
            ):
                errors.append(
                    f"Assertion '{assertion.id}' has an invalid "
                    f"value for attribute '{assertion.predicate}'. "
                    f"Expected value type '{expected_type}'"
                )

    if errors:
        raise ValueError(
            "Assertion validation failed:\n- "
            + "\n- ".join(errors)
        )
