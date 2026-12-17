from dataclasses import dataclass
import re

from opteranova.knowledge_graph.models import CompanyEntity

@dataclass(frozen=True)
class EntityMatch:
    candidate_id: str
    existing_id: str | None
    confidence: float
    reason: str

class EntityIdentityResolver:
    """Suggest identity matches; it never mutates or persists graph data."""
    def resolve(self, candidate: CompanyEntity, existing: list[CompanyEntity]) -> EntityMatch:
        same_type = [item for item in existing if item.canonical_type == candidate.canonical_type]
        candidate_name = self._normalize(candidate.name)
        exact = [item for item in same_type if self._normalize(item.name) == candidate_name]
        if len(exact) == 1:
            return EntityMatch(candidate.id, exact[0].id, 1.0, "same canonical type and normalized name")
        if len(exact) > 1:
            return EntityMatch(candidate.id, None, 0.0, "ambiguous normalized name")
        return EntityMatch(candidate.id, None, 0.0, "no sufficiently reliable match")

    @staticmethod
    def _normalize(value: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()
