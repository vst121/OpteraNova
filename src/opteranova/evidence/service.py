from opteranova.ontology.models import Evidence
from .repositories.base import EvidenceRepository

class EvidenceService:
    def __init__(self, repository: EvidenceRepository) -> None: self._repository = repository
    def save(self, evidence: Evidence) -> None:
        self._repository.save(evidence)
    def get_by_id(self, evidence_id: str) -> Evidence | None: return self._repository.get_by_id(evidence_id)
    def get_by_assessment_id(self, assessment_id: str) -> list[Evidence]: return self._repository.get_by_assessment_id(assessment_id)
