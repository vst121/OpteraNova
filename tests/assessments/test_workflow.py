
import pytest

from opteranova.assessments.repositories.memory import (
    InMemoryAssessmentRepository,
)
from opteranova.assessments.service import AssessmentService
from opteranova.assessments.workflow import AssessmentWorkflow
from opteranova.knowledge_graph.models import AssessmentStatus
from opteranova.knowledge_graph.repositories.memory import (
    InMemoryKnowledgeGraphRepository,
)
from opteranova.knowledge_graph.service import KnowledgeGraphService


@pytest.fixture
def workflow(ontology):
    assessment_repository = InMemoryAssessmentRepository()
    graph_repository = InMemoryKnowledgeGraphRepository()

    assessment_service = AssessmentService(
        assessment_repository
    )
    graph_service = KnowledgeGraphService(
        ontology=ontology,
        repository=graph_repository,
    )

    workflow = AssessmentWorkflow(
        assessment_service=assessment_service,
        knowledge_graph_service=graph_service,
    )

    return workflow, assessment_repository, graph_repository


def test_create_assessment_creates_knowledge_graph(
    workflow,
    ontology,
):
    workflow, assessment_repository, graph_repository = workflow

    assessment = workflow.create(
        organization_entity_id="org_001",
        ontology=ontology,
    )

    graph = graph_repository.get_by_assessment_id(assessment.id)

    assert assessment.status == AssessmentStatus.DRAFT
    assert assessment_repository.get_by_id(assessment.id) == assessment

    assert graph is not None
    assert graph.assessment_id == assessment.id
    assert graph.entities == []
    assert graph.relationships == []


def test_start_assessment(workflow, ontology):
    workflow, _, _ = workflow

    assessment = workflow.create("org_001", ontology)
    result = workflow.start(assessment.id)

    assert result.status == AssessmentStatus.IN_PROGRESS
    assert result.started_at is not None


def test_complete_assessment(workflow, ontology):
    workflow, _, _ = workflow

    assessment = workflow.create("org_001", ontology)
    workflow.start(assessment.id)

    result = workflow.complete(assessment.id)

    assert result.status == AssessmentStatus.COMPLETED
    assert result.completed_at is not None


def test_start_unknown_assessment_fails(workflow):
    workflow, _, _ = workflow

    with pytest.raises(ValueError, match="Assessment not found"):
        workflow.start("unknown_assessment")


def test_complete_draft_assessment_fails(workflow, ontology):
    workflow, _, _ = workflow

    assessment = workflow.create("org_001", ontology)

    with pytest.raises(
        ValueError,
        match="Only in-progress assessments",
    ):
        workflow.complete(assessment.id)

def test_create_removes_assessment_when_graph_creation_fails(
    ontology,
):
    assessment_repository = InMemoryAssessmentRepository()

    graph_repository = InMemoryKnowledgeGraphRepository()

    graph_repository.save = lambda graph: (
        _ for _ in ()
    ).throw(RuntimeError("Graph persistence failed"))

    assessment_service = AssessmentService(
        assessment_repository
    )

    graph_service = KnowledgeGraphService(
        ontology=ontology,
        repository=graph_repository,
    )

    workflow = AssessmentWorkflow(
        assessment_service=assessment_service,
        knowledge_graph_service=graph_service,
    )

    with pytest.raises(
        RuntimeError,
        match="Graph persistence failed",
    ):
        workflow.create("org_001", ontology)

    assert len(assessment_repository._assessments) == 0