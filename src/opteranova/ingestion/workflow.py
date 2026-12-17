
from opteranova.assessments.repositories.base import AssessmentRepository
from opteranova.knowledge_graph.models import AssessmentStatus
from opteranova.ingestion.adapters.company_profile import CompanyProfileAdapter
from opteranova.ingestion.adapters.document import DocumentContentAdapter
from opteranova.ingestion.adapters.website import WebsiteContentAdapter
from opteranova.ingestion.company_profile import CompanyProfile
from opteranova.ingestion.document_content import DocumentContent
from opteranova.ingestion.models import SourceContent
from opteranova.ingestion.service import SourceContentService
from opteranova.ingestion.website_content import WebsiteContent


class IngestionWorkflow:
    def __init__(
        self,
        source_service: SourceContentService,
        assessment_repository: AssessmentRepository,
        company_profile_adapter: CompanyProfileAdapter,
        document_content_adapter: DocumentContentAdapter | None = None,
        website_content_adapter: WebsiteContentAdapter | None = None,
    ) -> None:
        self._source_service = source_service
        self._assessment_repository = assessment_repository
        self._company_profile_adapter = company_profile_adapter
        self._document_content_adapter = (
            document_content_adapter or DocumentContentAdapter()
        )
        self._website_content_adapter = (
            website_content_adapter or WebsiteContentAdapter()
        )

    def ingest(self, source: SourceContent) -> None:
        self._get_active_assessment(source.assessment_id)
        self._source_service.save(source)

    def ingest_company_profile(
        self,
        profile: CompanyProfile,
        assessment_id: str,
    ) -> SourceContent:
        self._get_active_assessment(assessment_id)

        source = self._company_profile_adapter.convert(
            profile=profile,
            assessment_id=assessment_id,
        )

        self._source_service.save(source)
        return source

    def ingest_website(
        self,
        website: WebsiteContent,
        assessment_id: str,
    ) -> SourceContent:
        self._get_active_assessment(assessment_id)

        source = self._website_content_adapter.convert(
            website=website,
            assessment_id=assessment_id,
        )

        self._source_service.save(source)
        return source

    def ingest_document(
        self,
        document: DocumentContent,
        assessment_id: str,
    ) -> SourceContent:
        self._get_active_assessment(assessment_id)

        source = self._document_content_adapter.convert(
            document=document,
            assessment_id=assessment_id,
        )

        self._source_service.save(source)
        return source

    def get_source(self, source_id: str) -> SourceContent | None:
        return self._source_service.get_by_id(source_id)

    def get_sources(
        self,
        assessment_id: str,
    ) -> list[SourceContent]:
        return self._source_service.get_by_assessment_id(assessment_id)

    def _get_active_assessment(self, assessment_id: str):
        assessment = self._assessment_repository.get_by_id(assessment_id)

        if assessment is None:
            raise ValueError(
                f"Assessment '{assessment_id}' does not exist."
            )

        if assessment.status != AssessmentStatus.IN_PROGRESS:
            raise ValueError(
                f"Cannot ingest sources into an assessment "
                f"with status '{assessment.status.value}'."
            )

        return assessment
