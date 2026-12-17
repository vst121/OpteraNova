
from opteranova.ingestion.adapters.document import DocumentContentAdapter
from opteranova.ingestion.document_content import DocumentContent
from opteranova.ingestion.models import SourceType


def test_converts_document_content_to_source_content():
    adapter = DocumentContentAdapter()

    document = DocumentContent(
        filename="company-report.pdf",
        content="Company information.",
        media_type="application/pdf",
    )

    source = adapter.convert(
        document=document,
        assessment_id="assessment_001",
    )

    assert source.assessment_id == "assessment_001"
    assert source.source_type == SourceType.DOCUMENT
    assert source.source_reference == "document:company-report.pdf"
    assert source.title == "company-report.pdf"
    assert source.content == "Company information."
    assert source.metadata["filename"] == "company-report.pdf"
    assert source.metadata["media_type"] == "application/pdf"


def test_converts_document_without_media_type():
    adapter = DocumentContentAdapter()

    document = DocumentContent(
        filename="report.txt",
        content="Company information.",
    )

    source = adapter.convert(
        document=document,
        assessment_id="assessment_001",
    )

    assert source.metadata["media_type"] is None


def test_generates_unique_source_ids():
    adapter = DocumentContentAdapter()

    document = DocumentContent(
        filename="report.pdf",
        content="Company information.",
    )

    first = adapter.convert(document, "assessment_001")
    second = adapter.convert(document, "assessment_001")

    assert first.id != second.id
