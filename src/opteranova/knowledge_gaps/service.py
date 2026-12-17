from opteranova.ontology.models import KnowledgeGap
from .repositories.base import KnowledgeGapRepository

class KnowledgeGapService:
    def __init__(self, repository: KnowledgeGapRepository) -> None:
        self._repository = repository
    def save(self, assessment_id: str, gap: KnowledgeGap) -> None:
        self._repository.save(assessment_id, gap)
    def get_by_id(self, gap_id: str) -> KnowledgeGap | None:
        return self._repository.get_by_id(gap_id)
    def get_by_assessment_id(self, assessment_id: str) -> list[KnowledgeGap]:
        return self._repository.get_by_assessment_id(assessment_id)
