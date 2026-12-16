
from datetime import UTC, datetime

import pytest

from opteranova.knowledge_graph.models import (
    CompanyEntity,
    CompanyKnowledgeGraph,
)
from opteranova.knowledge_graph.repositories.memory import (
    InMemoryKnowledgeGraphRepository,
)
from opteranova.knowledge_graph.service import KnowledgeGraphService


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


@pytest.fixture
def service(ontology, repository) -> KnowledgeGraphService:
    return KnowledgeGraphService(
        ontology=ontology,
        repository=repository,
    )


def test_save_valid_graph(service, repository, graph):
    service.save(graph)

    assert repository.get_by_id("graph_001") == graph


def test_invalid_graph_is_rejected(service, repository, graph):
    invalid_graph = graph.model_copy(
        update={
            "entities": [
                graph.entities[0].model_copy(
                    update={"canonical_type": "unknown_entity"}
                )
            ]
        }
    )

    with pytest.raises(ValueError):
        service.save(invalid_graph)

    assert repository.get_by_id("graph_001") is None


def test_get_by_id(service, graph):
    service.save(graph)

    result = service.get_by_id("graph_001")

    assert result == graph


def test_get_by_id_returns_none_for_unknown_id(service):
    assert service.get_by_id("unknown_graph") is None


def test_get_by_assessment_id(service, graph):
    service.save(graph)

    result = service.get_by_assessment_id("assessment_001")

    assert result == graph


def test_get_by_assessment_id_returns_none_for_unknown_id(service):
    assert service.get_by_assessment_id("unknown_assessment") is None
