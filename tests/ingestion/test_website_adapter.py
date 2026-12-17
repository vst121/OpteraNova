
from opteranova.ingestion.adapters.website import WebsiteContentAdapter
from opteranova.ingestion.models import SourceType
from opteranova.ingestion.website_content import WebsiteContent


def test_converts_website_content_to_source_content():
    adapter = WebsiteContentAdapter()

    website = WebsiteContent(
        website_url="https://example.com",
        title="Example Company",
        content="Company information.",
    )

    source = adapter.convert(
        website=website,
        assessment_id="assessment_001",
    )

    assert source.assessment_id == "assessment_001"
    assert source.source_type == SourceType.WEBSITE
    assert source.source_reference == "https://example.com/"
    assert source.title == "Example Company"
    assert source.content == "Company information."
    assert source.metadata["website_url"] == "https://example.com/"


def test_uses_website_url_when_title_is_missing():
    adapter = WebsiteContentAdapter()

    website = WebsiteContent(
        website_url="https://example.com",
        content="Company information.",
    )

    source = adapter.convert(
        website=website,
        assessment_id="assessment_001",
    )

    assert source.title == "https://example.com/"


def test_generates_unique_source_ids():
    adapter = WebsiteContentAdapter()

    website = WebsiteContent(
        website_url="https://example.com",
        content="Company information.",
    )

    first = adapter.convert(website, "assessment_001")
    second = adapter.convert(website, "assessment_001")

    assert first.id != second.id
