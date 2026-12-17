from opteranova.ontology.models import Assertion, OntologyDefinition
from opteranova.ontology.validator import validate_assertions
from .repositories.base import AssertionRepository

class AssertionService:
    def __init__(self, ontology: OntologyDefinition, repository: AssertionRepository) -> None: self._ontology, self._repository = ontology, repository
    def save(self, assessment_id: str, assertion: Assertion) -> None:
        validate_assertions(self._ontology, [assertion])
        self._repository.save(assessment_id, assertion)
    def get_by_id(self, assertion_id: str) -> Assertion | None: return self._repository.get_by_id(assertion_id)
    def get_by_assessment_id(self, assessment_id: str) -> list[Assertion]: return self._repository.get_by_assessment_id(assessment_id)
