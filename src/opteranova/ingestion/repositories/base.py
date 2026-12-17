
from typing import Protocol

from opteranova.ingestion.models import SourceContent


class SourceContentRepository(Protocol):
    def save(self, source: SourceContent) -> None:
        ...

    def get_by_id(
        self,
        source_id: str,
    ) -> SourceContent | None:
        ...

    def get_by_assessment_id(
        self,
        assessment_id: str,
    ) -> list[SourceContent]:
        ...
