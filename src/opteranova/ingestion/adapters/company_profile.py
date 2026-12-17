
from datetime import UTC, datetime
from uuid import uuid4

from opteranova.ingestion.company_profile import CompanyProfile
from opteranova.ingestion.models import SourceContent, SourceType


class CompanyProfileAdapter:
    def convert(
        self,
        profile: CompanyProfile,
        assessment_id: str,
    ) -> SourceContent:
        content = profile.model_dump_json(indent=2)

        return SourceContent(
            id=f"source_{uuid4().hex}",
            assessment_id=assessment_id,
            source_type=SourceType.COMPANY_PROFILE,
            source_reference=f"company-profile:{profile.company_name}",
            title=f"Company Profile: {profile.company_name}",
            content=content,
            retrieved_at=datetime.now(UTC),
            metadata={
                "company_name": profile.company_name,
                "industry": profile.industry,
            },
        )
