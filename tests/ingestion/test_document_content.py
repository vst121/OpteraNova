
import pytest
from pydantic import ValidationError

from opteranova.ingestion.document_content import DocumentContent


def test_valid_document_content():
    document = DocumentContent(
        filename="company-report.pdf",
        content="Company information.",
        media_type="application/pdf",
    )

    assert document.filename == "company-report.pdf"
    assert document.content == "Company information."
    assert document.media_type == "application/pdf"


def test_filename_is_required():
    with pytest.raises(ValidationError):
        DocumentContent(content="Company information.")


def test_content_is_required():
    with pytest.raises(ValidationError):
        DocumentContent(filename="report.pdf")


def test_empty_content_is_rejected():
    with pytest.raises(ValidationError):
        DocumentContent(
            filename="report.pdf",
            content="   ",
        )


def test_empty_filename_is_rejected():
    with pytest.raises(ValidationError):
        DocumentContent(
            filename="   ",
            content="Company information.",
        )


def test_media_type_is_optional():
    document = DocumentContent(
        filename="report.pdf",
        content="Company information.",
    )

    assert document.media_type is None


def test_optional_media_type_cannot_contain_only_whitespace():
    with pytest.raises(ValidationError):
        DocumentContent(
            filename="report.pdf",
            content="Company information.",
            media_type="   ",
        )
