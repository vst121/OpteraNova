
from opteranova.knowledge_graph.models import CompanyKnowledgeGraph
from opteranova.ontology.models import OntologyDefinition


def validate_knowledge_graph(
    ontology: OntologyDefinition,
    graph: CompanyKnowledgeGraph,
) -> None:
    errors = []

    entities_by_id = {
        entity.id: entity
        for entity in graph.entities
    }

    ontology_entities = {
        entity.id: entity
        for entity in ontology.entities
    }

    ontology_relationships = {
        relationship.id: relationship
        for relationship in ontology.relationships
    }

    # Validate entity canonical types.
    for entity in graph.entities:
        if entity.canonical_type not in ontology_entities:
            errors.append(
                f"Entity '{entity.id}' has unknown canonical type "
                f"'{entity.canonical_type}'."
            )

    # Validate relationship definitions and endpoints.
    for relationship in graph.relationships:
        definition = ontology_relationships.get(
            relationship.canonical_type
        )

        if definition is None:
            errors.append(
                f"Relationship '{relationship.id}' has unknown "
                f"canonical type '{relationship.canonical_type}'."
            )
            continue

        source = entities_by_id.get(
            relationship.source_entity_id
        )
        target = entities_by_id.get(
            relationship.target_entity_id
        )

        if source is None or target is None:
            continue

        if source.canonical_type != definition.source:
            errors.append(
                f"Relationship '{relationship.id}' expects source "
                f"type '{definition.source}', but received "
                f"'{source.canonical_type}'."
            )

        if target.canonical_type != definition.target:
            errors.append(
                f"Relationship '{relationship.id}' expects target "
                f"type '{definition.target}', but received "
                f"'{target.canonical_type}'."
            )

    if errors:
        raise ValueError(
            "Knowledge graph validation failed:\n- "
            + "\n- ".join(errors)
        )
