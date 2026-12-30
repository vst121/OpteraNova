
from opteranova.knowledge_graph.models import AssessmentStatus, CompanyAssessment


class InMemoryAssessmentRepository:
    def __init__(self) -> None:
        self._assessments: dict[str, CompanyAssessment] = {}

    def save(self, assessment: CompanyAssessment) -> None:
        self._assessments[assessment.id] = assessment

    def list_all(self, status: AssessmentStatus | None = None) -> list[CompanyAssessment]:
        assessments = self._assessments.values()
        if status is not None:
            assessments = (item for item in assessments if item.status == status)
        return list(assessments)

    def get_by_id(
        self,
        assessment_id: str,
    ) -> CompanyAssessment | None:
        return self._assessments.get(assessment_id)

    def delete(self, assessment_id: str) -> None:
        self._assessments.pop(assessment_id, None)
