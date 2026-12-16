
from datetime import UTC, datetime

import pytest

from opteranova.knowledge_graph.models import (
    CompanyEntity,
    CompanyKnowledgeGraph,
)
from opteranova.knowledge_graph.repositories.memory import (
    InMemoryKnowledgeGraphRepository,
)


@pytest.fixture
def graph() -> CompanyKnowledgeGraph:
    now = datetime.now(UTC)

    return CompanyKnowledgeGraph(
        id="graph_001",
        assessment_id="assessment_001",
        entities=[
            CompanyEntity(
                id="org_001",
                canonical_type="organization",
                name="Example Company",
                created_at=now,
                updated_at=now,
            )
        ],
        created_at=now,
        updated_at=now,
    )


@pytest.fixture
def repository() -> InMemoryKnowledgeGraphRepository:
    return InMemoryKnowledgeGraphRepository()


def test_save_and_get_by_id(repository, graph):
    repository.save(graph)

    result = repository.get_by_id("graph_001")

    assert result == graph


def test_get_by_id_returns_none_for_unknown_id(repository):
    result = repository.get_by_id("unknown_graph")

    assert result is None


def test_get_by_assessment_id(repository, graph):
    repository.save(graph)

    result = repository.get_by_assessment_id("assessment_001")

    assert result == graph


def test_get_by_assessment_id_returns_none_for_unknown_id(repository):
    result = repository.get_by_assessment_id("unknown_assessment")

    assert result is None


def test_save_replaces_existing_graph_with_same_id(repository, graph):
    repository.save(graph)

    updated_graph = graph.model_copy(
        update={"assessment_id": "assessment_002"}
    )
    repository.save(updated_graph)

    result = repository.get_by_id("graph_001")

    assert result == updated_graph
    assert result.assessment_id == "assessment_002"
