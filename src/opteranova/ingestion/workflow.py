
from opteranova.assessments.repositories.base import AssessmentRepository
from opteranova.knowledge_graph.models import AssessmentStatus
from opteranova.ingestion.models import SourceContent
from opteranova.ingestion.service import SourceContentService


class IngestionWorkflow:
    def __init__(
        self,
        source_service: SourceContentService,
        assessment_repository: AssessmentRepository,
    ) -> None:
        self._source_service = source_service
        self._assessment_repository = assessment_repository

    def ingest(self, source: SourceContent) -> None:
        assessment = self._assessment_repository.get_by_id(
            source.assessment_id
        )

        if assessment is None:
            raise ValueError(
                f"Assessment '{source.assessment_id}' does not exist."
            )

        if assessment.status != AssessmentStatus.IN_PROGRESS:
            raise ValueError(
                f"Cannot ingest sources into an assessment "
                f"with status '{assessment.status.value}'."
            )

        self._source_service.save(source)

    def get_source(self, source_id: str) -> SourceContent | None:
        return self._source_service.get_by_id(source_id)

    def get_sources(
        self,
        assessment_id: str,
    ) -> list[SourceContent]:
        return self._source_service.get_by_assessment_id(assessment_id)
