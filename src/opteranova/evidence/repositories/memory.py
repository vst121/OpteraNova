from opteranova.ontology.models import Evidence
from .base import EvidenceRepository

class InMemoryEvidenceRepository(EvidenceRepository):
    def __init__(self) -> None: self._items: dict[str, Evidence] = {}
    def save(self, evidence: Evidence) -> None: self._items[evidence.id] = evidence
    def get_by_id(self, evidence_id: str) -> Evidence | None: return self._items.get(evidence_id)
    def get_by_assessment_id(self, assessment_id: str) -> list[Evidence]:
        return [x for x in self._items.values() if x.source_id.startswith(f"assessment:{assessment_id}:") or x.source_id == assessment_id]
