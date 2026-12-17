
from datetime import UTC, datetime

import pytest

from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.ingestion.repositories.memory import (
    InMemorySourceContentRepository,
)
from opteranova.ingestion.service import SourceContentService


@pytest.fixture
def service():
    repository = InMemorySourceContentRepository()
    return SourceContentService(repository)


@pytest.fixture
def source():
    return SourceContent(
        id="source_001",
        assessment_id="assessment_001",
        source_type=SourceType.WEBSITE,
        source_reference="https://example.com",
        title="Company Website",
        content="Company information.",
        retrieved_at=datetime.now(UTC),
    )


def test_save_and_get_by_id(service, source):
    service.save(source)

    result = service.get_by_id(source.id)

    assert result == source


def test_get_by_id_returns_none_for_unknown_id(service):
    assert service.get_by_id("unknown") is None


def test_get_by_assessment_id(service, source):
    second_source = source.model_copy(
        update={
            "id": "source_002",
            "source_reference": "https://example.com/about",
        }
    )

    service.save(source)
    service.save(second_source)

    result = service.get_by_assessment_id("assessment_001")

    assert len(result) == 2
    assert {item.id for item in result} == {
        "source_001",
        "source_002",
    }


def test_get_by_assessment_id_returns_empty_list(service):
    assert service.get_by_assessment_id("unknown") == []
