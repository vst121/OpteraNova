
from pydantic import Field, field_validator

from opteranova.ontology.models import StrictModel


class DocumentContent(StrictModel):
    filename: str = Field(min_length=1)
    content: str = Field(min_length=1)
    media_type: str | None = None

    @field_validator("filename", "content", "media_type")
    @classmethod
    def validate_text(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Text fields cannot contain only whitespace.")
        return value.strip() if value is not None else None
