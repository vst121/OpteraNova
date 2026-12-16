
from collections import Counter

from opteranova.ontology.models import OntologyDefinition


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

    # Check global identifier uniqueness.
    all_identifiers = [
        identifier
        for values in identifiers.values()
        for identifier in values
    ]

    global_duplicates = _find_duplicates(all_identifiers)

    if global_duplicates:
        errors.append(
            f"Identifiers must be globally unique: "
            f"{global_duplicates}"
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
