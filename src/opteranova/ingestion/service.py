
from opteranova.ingestion.models import SourceContent
from opteranova.ingestion.repositories.base import SourceContentRepository


class SourceContentService:
    def __init__(
        self,
        repository: SourceContentRepository,
    ) -> None:
        self._repository = repository

    def save(self, source: SourceContent) -> None:
        self._repository.save(source)

    def get_by_id(self, source_id: str) -> SourceContent | None:
        return self._repository.get_by_id(source_id)

    def get_by_assessment_id(
        self,
        assessment_id: str,
    ) -> list[SourceContent]:
        return self._repository.get_by_assessment_id(assessment_id)
