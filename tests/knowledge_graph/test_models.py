
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from opteranova.knowledge_graph.models import (
    AssessmentStatus,
    CompanyAssessment,
    CompanyEntity,
    CompanyKnowledgeGraph,
    CompanyRelationship,
)


@pytest.fixture
def now():
    return datetime.now(timezone.utc)


def create_entity(now, **overrides):
    data = {
        "id": "entity_001",
        "canonical_type": "organization",
        "name": "Caterpillar Energy Solutions",
        "created_at": now,
        "updated_at": now,
    }
    data.update(overrides)
    return CompanyEntity(**data)


def test_valid_company_entity(now):
    entity = create_entity(
        now,
        attributes={"industry": "Energy", "employee_count": 500},
    )

    assert entity.id == "entity_001"
    assert entity.canonical_type == "organization"
    assert entity.attributes["industry"] == "Energy"


def test_company_entity_rejects_unknown_fields(now):
    with pytest.raises(ValidationError):
        create_entity(now, unknown_field="invalid")


def test_valid_company_relationship(now):
    relationship = CompanyRelationship(
        id="relationship_001",
        canonical_type="has_unit",
        source_entity_id="entity_001",
        target_entity_id="entity_002",
        created_at=now,
    )

    assert relationship.canonical_type == "has_unit"


def test_relationship_rejects_self_reference(now):
    with pytest.raises(ValidationError, match="cannot connect an entity to itself"):
        CompanyRelationship(
            id="relationship_001",
            canonical_type="has_unit",
            source_entity_id="entity_001",
            target_entity_id="entity_001",
            created_at=now,
        )


def test_valid_company_assessment(now):
    assessment = CompanyAssessment(
        id="assessment_001",
        organization_entity_id="entity_001",
        ontology_id="opteranova.business",
        ontology_version="0.1.0",
        status=AssessmentStatus.IN_PROGRESS,
        started_at=now,
    )

    assert assessment.status == AssessmentStatus.IN_PROGRESS
    assert assessment.ontology_version == "0.1.0"


def test_completed_assessment_requires_completion_date(now):
    with pytest.raises(ValidationError, match="completed_at is required"):
        CompanyAssessment(
            id="assessment_001",
            organization_entity_id="entity_001",
            ontology_id="opteranova.business",
            ontology_version="0.1.0",
            status=AssessmentStatus.COMPLETED,
            started_at=now,
        )


def test_assessment_rejects_invalid_completion_date(now):
    with pytest.raises(ValidationError, match="cannot be earlier"):
        CompanyAssessment(
            id="assessment_001",
            organization_entity_id="entity_001",
            ontology_id="opteranova.business",
            ontology_version="0.1.0",
            status=AssessmentStatus.COMPLETED,
            started_at=now,
            completed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )


def test_valid_company_knowledge_graph(now):
    graph = CompanyKnowledgeGraph(
        id="graph_001",
        assessment_id="assessment_001",
        entities=[
            create_entity(now),
            create_entity(
                now,
                id="entity_002",
                canonical_type="business_unit",
                name="Manufacturing",
            ),
        ],
        relationships=[
            CompanyRelationship(
                id="relationship_001",
                canonical_type="has_unit",
                source_entity_id="entity_001",
                target_entity_id="entity_002",
                created_at=now,
            )
        ],
        created_at=now,
        updated_at=now,
    )

    assert len(graph.entities) == 2
    assert len(graph.relationships) == 1


def test_graph_rejects_duplicate_entity_ids(now):
    entity = create_entity(now)

    with pytest.raises(ValidationError, match="Duplicate entity IDs"):
        CompanyKnowledgeGraph(
            id="graph_001",
            assessment_id="assessment_001",
            entities=[entity, entity],
            created_at=now,
            updated_at=now,
        )


def test_graph_rejects_duplicate_relationship_ids(now):
    relationship = CompanyRelationship(
        id="relationship_001",
        canonical_type="has_unit",
        source_entity_id="entity_001",
        target_entity_id="entity_002",
        created_at=now,
    )

    with pytest.raises(ValidationError, match="Duplicate relationship IDs"):
        CompanyKnowledgeGraph(
            id="graph_001",
            assessment_id="assessment_001",
            relationships=[relationship, relationship],
            created_at=now,
            updated_at=now,
        )


def test_graph_rejects_unknown_source_entity(now):
    relationship = CompanyRelationship(
        id="relationship_001",
        canonical_type="has_unit",
        source_entity_id="unknown_entity",
        target_entity_id="entity_002",
        created_at=now,
    )

    with pytest.raises(ValidationError, match="Unknown source entity"):
        CompanyKnowledgeGraph(
            id="graph_001",
            assessment_id="assessment_001",
            entities=[create_entity(now)],
            relationships=[relationship],
            created_at=now,
            updated_at=now,
        )


def test_graph_rejects_unknown_target_entity(now):
    relationship = CompanyRelationship(
        id="relationship_001",
        canonical_type="has_unit",
        source_entity_id="entity_001",
        target_entity_id="unknown_entity",
        created_at=now,
    )

    with pytest.raises(ValidationError, match="Unknown target entity"):
        CompanyKnowledgeGraph(
            id="graph_001",
            assessment_id="assessment_001",
            entities=[create_entity(now)],
            relationships=[relationship],
            created_at=now,
            updated_at=now,
        )
