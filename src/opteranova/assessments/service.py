
from datetime import UTC, datetime
from uuid import uuid4

from opteranova.assessments.repositories.base import AssessmentRepository
from opteranova.knowledge_graph.models import (
    AssessmentStatus,
    CompanyAssessment,
)
from opteranova.ontology.models import OntologyDefinition


class AssessmentService:
    def __init__(
        self,
        repository: AssessmentRepository,
    ) -> None:
        self._repository = repository

    def create(
        self,
        organization_entity_id: str,
        ontology: OntologyDefinition,
    ) -> CompanyAssessment:
        assessment = CompanyAssessment(
            id=f"assessment_{uuid4().hex}",
            organization_entity_id=organization_entity_id,
            ontology_id=ontology.metadata.id,
            ontology_version=ontology.metadata.version,
            status=AssessmentStatus.DRAFT,
        )

        self._repository.save(assessment)
        return assessment

    def start(self, assessment_id: str) -> CompanyAssessment:
        assessment = self._get_existing(assessment_id)

        if assessment.status != AssessmentStatus.DRAFT:
            raise ValueError(
                "Only draft assessments can be started."
            )

        updated = assessment.model_copy(
            update={
                "status": AssessmentStatus.IN_PROGRESS,
                "started_at": datetime.now(UTC),
            }
        )

        self._repository.save(updated)
        return updated

    def complete(self, assessment_id: str) -> CompanyAssessment:
        assessment = self._get_existing(assessment_id)

        if assessment.status != AssessmentStatus.IN_PROGRESS:
            raise ValueError(
                "Only in-progress assessments can be completed."
            )

        updated = assessment.model_copy(
            update={
                "status": AssessmentStatus.COMPLETED,
                "completed_at": datetime.now(UTC),
            }
        )

        self._repository.save(updated)
        return updated

    def _get_existing(
        self,
        assessment_id: str,
    ) -> CompanyAssessment:
        assessment = self._repository.get_by_id(assessment_id)

        if assessment is None:
            raise ValueError(
                f"Assessment not found: {assessment_id}"
            )

        return assessment

    def delete(self, assessment_id: str) -> None:
        self._repository.delete(assessment_id)