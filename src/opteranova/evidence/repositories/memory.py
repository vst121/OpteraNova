from opteranova.ontology.models import Evidence
from .base import EvidenceRepository

class InMemoryEvidenceRepository(EvidenceRepository):
    def __init__(self) -> None:
        self._items: dict[str, Evidence] = {}
        self._owners: dict[str, str] = {}
    def save(self, evidence: Evidence) -> None: self._items[evidence.id] = evidence
    def save_for_assessment(self, assessment_id: str, evidence: Evidence) -> None:
        self.save(evidence)
        self._owners[evidence.id] = assessment_id
    def get_by_id(self, evidence_id: str) -> Evidence | None: return self._items.get(evidence_id)
    def get_by_assessment_id(self, assessment_id: str) -> list[Evidence]:
        return [x for x in self._items.values() if self._owners.get(x.id) == assessment_id or x.source_id.startswith(f"assessment:{assessment_id}:") or x.source_id == assessment_id]
