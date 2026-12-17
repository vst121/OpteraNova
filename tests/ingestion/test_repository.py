
from datetime import UTC, datetime

import pytest

from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.ingestion.repositories.memory import (
    InMemorySourceContentRepository,
)


@pytest.fixture
def repository():
    return InMemorySourceContentRepository()


@pytest.fixture
def source():
    return SourceContent(
        id="source_001",
        assessment_id="assessment_001",
        source_type=SourceType.WEBSITE,
        source_reference="https://example.com",
        content="Example Company information.",
        retrieved_at=datetime.now(UTC),
    )


def test_save_and_get_by_id(repository, source):
    repository.save(source)

    result = repository.get_by_id("source_001")

    assert result == source


def test_get_by_id_returns_none_for_unknown_id(repository):
    assert repository.get_by_id("unknown_source") is None


def test_get_by_assessment_id(repository, source):
    repository.save(source)

    result = repository.get_by_assessment_id("assessment_001")

    assert result == [source]


def test_get_by_assessment_id_returns_multiple_sources(
    repository,
    source,
):
    second_source = source.model_copy(
        update={
            "id": "source_002",
            "source_type": SourceType.DOCUMENT,
            "source_reference": "company-profile.pdf",
        }
    )

    repository.save(source)
    repository.save(second_source)

    result = repository.get_by_assessment_id("assessment_001")

    assert len(result) == 2
    assert {item.id for item in result} == {
        "source_001",
        "source_002",
    }


def test_get_by_assessment_id_returns_empty_list(repository):
    assert repository.get_by_assessment_id("unknown_assessment") == []


def test_save_replaces_existing_source(repository, source):
    repository.save(source)

    updated_source = source.model_copy(
        update={"content": "Updated company information."}
    )
    repository.save(updated_source)

    result = repository.get_by_id("source_001")

    assert result == updated_source
    assert result.content == "Updated company information."

def test_sources_are_isolated_by_assessment(repository, source):
    second_source = source.model_copy(
        update={
            "id": "source_002",
            "assessment_id": "assessment_002",
        }
    )

    repository.save(source)
    repository.save(second_source)

    first_assessment_sources = repository.get_by_assessment_id(
        "assessment_001"
    )
    second_assessment_sources = repository.get_by_assessment_id(
        "assessment_002"
    )

    assert len(first_assessment_sources) == 1
    assert first_assessment_sources[0].id == "source_001"

    assert len(second_assessment_sources) == 1
    assert second_assessment_sources[0].id == "source_002"