from datetime import datetime
from pydantic import Field
from opteranova.ontology.models import StrictModel
from opteranova.ingestion.models import SourceType

class SourceChunk(StrictModel):
    id: str
    source_id: str
    assessment_id: str
    source_type: SourceType
    source_reference: str
    title: str | None = None
    content: str = Field(min_length=1)
    location: str | None = None
    retrieved_at: datetime

class SourceContext(StrictModel):
    source_id: str
    assessment_id: str
    source_type: SourceType
    source_reference: str
    title: str | None = None
    chunks: list[SourceChunk] = Field(min_length=1)
