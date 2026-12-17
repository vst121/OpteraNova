
from datetime import UTC, datetime

import pytest

from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.ingestion.repositories.memory import (
    InMemorySourceContentRepository,
)
from opteranova.ingestion.service import SourceContentService
from opteranova.ingestion.workflow import IngestionWorkflow


@pytest.fixture
def workflow():
    repository = InMemorySourceContentRepository()
    service = SourceContentService(repository)
    return IngestionWorkflow(service)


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


def test_ingest_source(workflow, source):
    workflow.ingest(source)

    assert workflow.get_source(source.id) == source


def test_get_source_returns_none_for_unknown_id(workflow):
    assert workflow.get_source("unknown") is None


def test_get_sources_by_assessment_id(workflow, source):
    workflow.ingest(source)

    second_source = source.model_copy(
        update={
            "id": "source_002",
            "source_reference": "https://example.com/about",
        }
    )
    workflow.ingest(second_source)

    result = workflow.get_sources("assessment_001")

    assert len(result) == 2


def test_get_sources_returns_empty_list_for_unknown_assessment(workflow):
    assert workflow.get_sources("unknown") == []
