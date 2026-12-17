
from opteranova.ingestion.models import SourceContent


class InMemorySourceContentRepository:
    def __init__(self) -> None:
        self._sources: dict[str, SourceContent] = {}

    def save(self, source: SourceContent) -> None:
        self._sources[source.id] = source

    def get_by_id(
        self,
        source_id: str,
    ) -> SourceContent | None:
        return self._sources.get(source_id)

    def get_by_assessment_id(
        self,
        assessment_id: str,
    ) -> list[SourceContent]:
        return [
            source
            for source in self._sources.values()
            if source.assessment_id == assessment_id
        ]
