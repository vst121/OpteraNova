
from pydantic import Field, HttpUrl, field_validator

from opteranova.ontology.models import StrictModel


class WebsiteContent(StrictModel):
    website_url: HttpUrl
    content: str = Field(min_length=1)
    title: str | None = None

    @field_validator("content", "title")
    @classmethod
    def validate_text(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Text fields cannot contain only whitespace.")
        return value.strip() if value is not None else None
