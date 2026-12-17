
from opteranova.ingestion.models import SourceContent
from opteranova.ingestion.service import SourceContentService


class IngestionWorkflow:
    def __init__(
        self,
        source_service: SourceContentService,
    ) -> None:
        self._source_service = source_service

    def ingest(self, source: SourceContent) -> None:
        self._source_service.save(source)

    def get_source(self, source_id: str) -> SourceContent | None:
        return self._source_service.get_by_id(source_id)

    def get_sources(
        self,
        assessment_id: str,
    ) -> list[SourceContent]:
        return self._source_service.get_by_assessment_id(assessment_id)
