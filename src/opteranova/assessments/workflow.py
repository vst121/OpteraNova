
from datetime import UTC, datetime
from uuid import uuid4

from opteranova.assessments.service import AssessmentService
from opteranova.knowledge_graph.models import (
    CompanyAssessment,
    CompanyKnowledgeGraph,
)
from opteranova.knowledge_graph.service import KnowledgeGraphService
from opteranova.ontology.models import OntologyDefinition


class AssessmentWorkflow:
    def __init__(
        self,
        assessment_service: AssessmentService,
        knowledge_graph_service: KnowledgeGraphService,
    ) -> None:
        self._assessment_service = assessment_service
        self._knowledge_graph_service = knowledge_graph_service

    def create(
        self,
        organization_entity_id: str,
        ontology: OntologyDefinition,
    ) -> CompanyAssessment:
        assessment = self._assessment_service.create(
            organization_entity_id=organization_entity_id,
            ontology=ontology,
        )

        now = datetime.now(UTC)

        graph = CompanyKnowledgeGraph(
            id=f"graph_{uuid4().hex}",
            assessment_id=assessment.id,
            created_at=now,
            updated_at=now,
        )

        try:
            self._knowledge_graph_service.save(graph)
        except Exception:
            self._assessment_service.delete(assessment.id)
            raise

        return assessment

    def start(self, assessment_id: str) -> CompanyAssessment:
        return self._assessment_service.start(assessment_id)

    def complete(self, assessment_id: str) -> CompanyAssessment:
        return self._assessment_service.complete(assessment_id)

    @staticmethod
    def _now():
        from datetime import UTC, datetime

        return datetime.now(UTC)
