import pytest
   
from datetime import datetime, UTC

from opteranova.knowledge_graph.models import (
    CompanyEntity,
    CompanyKnowledgeGraph,
    CompanyRelationship,
)
from opteranova.knowledge_graph.validator import (
    validate_knowledge_graph,
)


def test_valid_knowledge_graph_passes_validation(ontology):
    now = datetime.now(UTC)

    graph = CompanyKnowledgeGraph(
        id="graph_001",
        assessment_id="assessment_001",
        entities=[
            CompanyEntity(
                id="org_001",
                canonical_type="organization",
                name="Caterpillar Energy Solutions",
                created_at=now,
                updated_at=now,
            ),
            CompanyEntity(
                id="unit_001",
                canonical_type="business_unit",
                name="Manufacturing",
                created_at=now,
                updated_at=now,
            ),
        ],
        relationships=[
            CompanyRelationship(
                id="rel_001",
                canonical_type="has_unit",
                source_entity_id="org_001",
                target_entity_id="unit_001",
                created_at=now,
            )
        ],
        created_at=now,
        updated_at=now,
    )

    validate_knowledge_graph(ontology, graph)


def test_unknown_entity_type_is_rejected(ontology):
    now = datetime.now(UTC)

    graph = CompanyKnowledgeGraph(
        id="graph_001",
        assessment_id="assessment_001",
        entities=[
            CompanyEntity(
                id="entity_001",
                canonical_type="unknown_type",
                name="Unknown",
                created_at=now,
                updated_at=now,
            )
        ],
        created_at=now,
        updated_at=now,
    )

    with pytest.raises(ValueError, match="unknown canonical type"):
        validate_knowledge_graph(ontology, graph)


def test_incompatible_relationship_source_is_rejected(ontology):
    now = datetime.now(UTC)

    graph = CompanyKnowledgeGraph(
        id="graph_001",
        assessment_id="assessment_001",
        entities=[
            CompanyEntity(
                id="unit_001",
                canonical_type="business_unit",
                name="Manufacturing",
                created_at=now,
                updated_at=now,
            ),
            CompanyEntity(
                id="unit_002",
                canonical_type="business_unit",
                name="Assembly",
                created_at=now,
                updated_at=now,
            ),
        ],
        relationships=[
            CompanyRelationship(
                id="rel_001",
                canonical_type="has_unit",
                source_entity_id="unit_001",
                target_entity_id="unit_002",
                created_at=now,
            )
        ],
        created_at=now,
        updated_at=now,
    )

    with pytest.raises(ValueError, match="expects source type"):
        validate_knowledge_graph(ontology, graph)


def test_unknown_relationship_type_is_rejected(ontology):
    now = datetime.now(UTC)

    graph = CompanyKnowledgeGraph(
        id="graph_001",
        assessment_id="assessment_001",
        entities=[
            CompanyEntity(
                id="org_001",
                canonical_type="organization",
                name="Example",
                created_at=now,
                updated_at=now,
            ),
            CompanyEntity(
                id="unit_001",
                canonical_type="business_unit",
                name="Manufacturing",
                created_at=now,
                updated_at=now,
            ),
        ],
        relationships=[
            CompanyRelationship(
                id="rel_001",
                canonical_type="unknown_relationship",
                source_entity_id="org_001",
                target_entity_id="unit_001",
                created_at=now,
            )
        ],
        created_at=now,
        updated_at=now,
    )

    with pytest.raises(ValueError, match="unknown canonical type"):
        validate_knowledge_graph(ontology, graph)
