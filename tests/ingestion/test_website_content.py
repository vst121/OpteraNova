
import pytest
from pydantic import ValidationError

from opteranova.ingestion.website_content import WebsiteContent


def test_valid_website_content():
    website = WebsiteContent(
        website_url="https://example.com",
        title="Example Company",
        content="Company information.",
    )

    assert str(website.website_url) == "https://example.com/"
    assert website.title == "Example Company"


def test_website_url_is_required():
    with pytest.raises(ValidationError):
        WebsiteContent(content="Company information.")


def test_invalid_website_url_is_rejected():
    with pytest.raises(ValidationError):
        WebsiteContent(
            website_url="not-a-url",
            content="Company information.",
        )


def test_empty_content_is_rejected():
    with pytest.raises(ValidationError):
        WebsiteContent(
            website_url="https://example.com",
            content="   ",
        )


def test_optional_title_cannot_contain_only_whitespace():
    with pytest.raises(ValidationError):
        WebsiteContent(
            website_url="https://example.com",
            title="   ",
            content="Company information.",
        )
