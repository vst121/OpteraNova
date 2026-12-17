
from datetime import UTC, datetime
from uuid import uuid4

from opteranova.ingestion.document_content import DocumentContent
from opteranova.ingestion.models import SourceContent, SourceType


class DocumentContentAdapter:
    def convert(
        self,
        document: DocumentContent,
        assessment_id: str,
    ) -> SourceContent:
        return SourceContent(
            id=f"source_{uuid4().hex}",
            assessment_id=assessment_id,
            source_type=SourceType.DOCUMENT,
            source_reference=f"document:{document.filename}",
            title=document.filename,
            content=document.content,
            retrieved_at=datetime.now(UTC),
            metadata={
                "filename": document.filename,
                "media_type": document.media_type,
            },
        )
