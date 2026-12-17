from opteranova.ontology.models import KnowledgeGap
from .base import KnowledgeGapRepository

class InMemoryKnowledgeGapRepository:
    def __init__(self) -> None:
        self._items: dict[str, tuple[str, KnowledgeGap]] = {}
    def save(self, assessment_id: str, gap: KnowledgeGap) -> None:
        self._items[gap.id] = (assessment_id, gap)
    def get_by_id(self, gap_id: str) -> KnowledgeGap | None:
        item = self._items.get(gap_id)
        return item[1] if item else None
    def get_by_assessment_id(self, assessment_id: str) -> list[KnowledgeGap]:
        return [gap for owner, gap in self._items.values() if owner == assessment_id]
