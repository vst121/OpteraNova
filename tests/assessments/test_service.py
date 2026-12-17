
from datetime import UTC, datetime

import pytest

from opteranova.assessments.repositories.memory import (
    InMemoryAssessmentRepository,
)
from opteranova.assessments.service import AssessmentService
from opteranova.knowledge_graph.models import (
    AssessmentStatus,
    CompanyAssessment,
)


@pytest.fixture
def repository():
    return InMemoryAssessmentRepository()


@pytest.fixture
def service(repository):
    return AssessmentService(repository)


@pytest.fixture
def draft_assessment(repository):
    assessment = CompanyAssessment(
        id="assessment_001",
        organization_entity_id="org_001",
        ontology_id="opteranova.business",
        ontology_version="0.1.0",
        status=AssessmentStatus.DRAFT,
    )
    repository.save(assessment)
    return assessment


@pytest.fixture
def in_progress_assessment(repository):
    now = datetime.now(UTC)

    assessment = CompanyAssessment(
        id="assessment_002",
        organization_entity_id="org_001",
        ontology_id="opteranova.business",
        ontology_version="0.1.0",
        status=AssessmentStatus.IN_PROGRESS,
        started_at=now,
    )
    repository.save(assessment)
    return assessment


def test_create_assessment(service, repository, ontology):
    assessment = service.create("org_001", ontology)

    assert assessment.status == AssessmentStatus.DRAFT
    assert assessment.organization_entity_id == "org_001"
    assert assessment.ontology_id == ontology.metadata.id
    assert assessment.ontology_version == ontology.metadata.version
    assert assessment.started_at is None
    assert assessment.completed_at is None

    assert repository.get_by_id(assessment.id) == assessment


def test_start_assessment(service, draft_assessment):
    result = service.start(draft_assessment.id)

    assert result.status == AssessmentStatus.IN_PROGRESS
    assert result.started_at is not None
    assert result.completed_at is None


def test_complete_assessment(service, in_progress_assessment):
    result = service.complete(in_progress_assessment.id)

    assert result.status == AssessmentStatus.COMPLETED
    assert result.started_at is not None
    assert result.completed_at is not None
    assert result.completed_at >= result.started_at


def test_cannot_start_non_draft_assessment(
    service,
    in_progress_assessment,
):
    with pytest.raises(ValueError, match="Only draft assessments"):
        service.start(in_progress_assessment.id)


def test_cannot_complete_draft_assessment(
    service,
    draft_assessment,
):
    with pytest.raises(ValueError, match="Only in-progress assessments"):
        service.complete(draft_assessment.id)


def test_start_unknown_assessment_fails(service):
    with pytest.raises(ValueError, match="Assessment not found"):
        service.start("unknown_assessment")


def test_complete_unknown_assessment_fails(service):
    with pytest.raises(ValueError, match="Assessment not found"):
        service.complete("unknown_assessment")
