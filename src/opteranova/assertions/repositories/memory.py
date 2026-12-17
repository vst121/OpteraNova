from opteranova.ontology.models import Assertion
from .base import AssertionRepository

class InMemoryAssertionRepository(AssertionRepository):
    def __init__(self) -> None: self._items: dict[str, tuple[str, Assertion]] = {}
    def save(self, assessment_id: str, assertion: Assertion) -> None: self._items[assertion.id] = (assessment_id, assertion)
    def get_by_id(self, assertion_id: str) -> Assertion | None:
        item = self._items.get(assertion_id); return item[1] if item else None
    def get_by_assessment_id(self, assessment_id: str) -> list[Assertion]: return [x for aid, x in self._items.values() if aid == assessment_id]
