
from typing import Protocol

from opteranova.knowledge_graph.models import CompanyAssessment


class AssessmentRepository(Protocol):
    def list_all(self) -> list[CompanyAssessment]:
        ...

    def save(self, assessment: CompanyAssessment) -> None:
        ...

    def get_by_id(
        self,
        assessment_id: str,
    ) -> CompanyAssessment | None:
        ...

    def delete(self, assessment_id: str) -> None:
        ...
