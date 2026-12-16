
from datetime import UTC, datetime

import pytest

from opteranova.assessments.repositories.memory import (
    InMemoryAssessmentRepository,
)
from opteranova.knowledge_graph.models import (
    AssessmentStatus,
    CompanyAssessment,
)


@pytest.fixture
def assessment() -> CompanyAssessment:
    now = datetime.now(UTC)

    return CompanyAssessment(
        id="assessment_001",
        organization_entity_id="org_001",
        ontology_id="opteranova.business",
        ontology_version="0.1.0",
        status=AssessmentStatus.DRAFT,
        started_at=now,
    )


@pytest.fixture
def repository() -> InMemoryAssessmentRepository:
    return InMemoryAssessmentRepository()


def test_save_and_get_by_id(repository, assessment):
    repository.save(assessment)

    result = repository.get_by_id("assessment_001")

    assert result == assessment


def test_get_by_id_returns_none_for_unknown_id(repository):
    result = repository.get_by_id("unknown_assessment")

    assert result is None


def test_save_replaces_existing_assessment(repository, assessment):
    repository.save(assessment)

    updated_assessment = assessment.model_copy(
        update={"status": AssessmentStatus.IN_PROGRESS}
    )
    repository.save(updated_assessment)

    result = repository.get_by_id("assessment_001")

    assert result == updated_assessment
    assert result.status == AssessmentStatus.IN_PROGRESS
