from collections import Counter

from opteranova.ontology.models import OntologyDefinition


def validate_ontology(ontology: OntologyDefinition) -> None:
    errors: list[str] = []

    domain_ids = [item.id for item in ontology.domains]
    entity_ids = [item.id for item in ontology.entities]
    relationship_ids = [
        item.id for item in ontology.relationships
    ]

    # Check unique IDs within each category.
    for category, identifiers in {
        "Domain": domain_ids,
        "Entity": entity_ids,
        "Relationship": relationship_ids,
    }.items():
        duplicates = [
            identifier
            for identifier, count in Counter(identifiers).items()
            if count > 1
        ]

        if duplicates:
            errors.append(
                f"Duplicate {category} IDs: {duplicates}"
            )

    # Check metadata domain references.
    for domain_id in ontology.metadata.domains:
        if domain_id not in domain_ids:
            errors.append(
                f"Unknown metadata domain: {domain_id}"
            )

    # Check entity domains.
    for entity in ontology.entities:
        if entity.domain not in domain_ids:
            errors.append(
                f"Entity '{entity.id}' references "
                f"unknown domain '{entity.domain}'"
            )

        attribute_ids = [
            attribute.id for attribute in entity.attributes
        ]

        duplicates = [
            identifier
            for identifier, count in Counter(
                attribute_ids
            ).items()
            if count > 1
        ]

        if duplicates:
            errors.append(
                f"Entity '{entity.id}' has duplicate "
                f"attributes: {duplicates}"
            )

    # Check relationship domains and endpoints.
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

