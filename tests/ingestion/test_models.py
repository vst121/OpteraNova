from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from opteranova.ingestion.models import (
    SourceContent,
    SourceType,
)


@pytest.fixture
def source_content():
    return SourceContent(
        id="source_001",
        assessment_id="assessment_001",
        source_type=SourceType.WEBSITE,
        source_reference="https://example.com",
        title="Company Overview",
        content="Example Company provides industrial solutions.",
        retrieved_at=datetime.now(UTC),
    )


def test_create_valid_source_content(source_content):
    assert source_content.id == "source_001"
    assert source_content.assessment_id == "assessment_001"
    assert source_content.source_type == SourceType.WEBSITE
    assert source_content.source_reference == "https://example.com"
    assert source_content.title == "Company Overview"
    assert source_content.metadata == {}


def test_source_content_requires_non_empty_reference():
    with pytest.raises(ValidationError):
        SourceContent(
            id="source_001",
            assessment_id="assessment_001",
            source_type=SourceType.WEBSITE,
            source_reference=" ",
            content="Some content",
            retrieved_at=datetime.now(UTC),
        )


def test_source_content_requires_non_empty_content():
    with pytest.raises(ValidationError):
        SourceContent(
            id="source_001",
            assessment_id="assessment_001",
            source_type=SourceType.DOCUMENT,
            source_reference="document.pdf",
            content="",
            retrieved_at=datetime.now(UTC),
        )


def test_source_content_supports_metadata(source_content):
    source = source_content.model_copy(
        update={
            "metadata": {
                "language": "en",
                "page_count": 5,
            }
        }
    )

    assert source.metadata["language"] == "en"
    assert source.metadata["page_count"] == 5


def test_source_content_supports_optional_title():
    source = SourceContent(
        id="source_002",
        assessment_id="assessment_001",
        source_type=SourceType.COMPANY_PROFILE,
        source_reference="user_input",
        content="Company profile information.",
        retrieved_at=datetime.now(UTC),
    )

    assert source.title is None


def test_invalid_source_type_is_rejected():
    with pytest.raises(ValidationError):
        SourceContent(
            id="source_003",
            assessment_id="assessment_001",
            source_type="unknown",
            source_reference="example",
            content="Some content",
            retrieved_at=datetime.now(UTC),
        )
