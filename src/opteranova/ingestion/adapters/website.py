
from datetime import UTC, datetime
from uuid import uuid4

from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.ingestion.website_content import WebsiteContent


class WebsiteContentAdapter:
    def convert(
        self,
        website: WebsiteContent,
        assessment_id: str,
    ) -> SourceContent:
        website_url = str(website.website_url)

        return SourceContent(
            id=f"source_{uuid4().hex}",
            assessment_id=assessment_id,
            source_type=SourceType.WEBSITE,
            source_reference=website_url,
            title=website.title or website_url,
            content=website.content,
            retrieved_at=datetime.now(UTC),
            metadata={
                "website_url": website_url,
            },
        )
