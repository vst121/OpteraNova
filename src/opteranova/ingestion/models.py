
from datetime import datetime
from enum import Enum

from pydantic import Field

from opteranova.ontology.models import StrictModel


class SourceType(str, Enum):
    COMPANY_PROFILE = "company_profile"
    WEBSITE = "website"
    DOCUMENT = "document"


class SourceContent(StrictModel):
    id: str
    assessment_id: str

    source_type: SourceType
    source_reference: str = Field(min_length=1)

    title: str | None = None
    content: str = Field(min_length=1)

    retrieved_at: datetime

    metadata: dict[str, object] = Field(default_factory=dict)
