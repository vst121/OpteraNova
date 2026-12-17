from datetime import UTC, datetime
import pytest

from opteranova.agent_boundary import ApplicationExtractionBoundary, ExtractionResult
from opteranova.assertions.repositories.memory import InMemoryAssertionRepository
from opteranova.evidence.repositories.memory import InMemoryEvidenceRepository
from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.ingestion.repositories.memory import InMemorySourceContentRepository
from opteranova.knowledge_graph.models import CompanyEntity


@pytest.fixture
def boundary_context(ontology):
    from opteranova.assessments.repositories.memory import InMemoryAssessmentRepository
    from opteranova.knowledge_graph.repositories.memory import InMemoryKnowledgeGraphRepository
    from opteranova.assessments.workflow import AssessmentWorkflow
    from opteranova.assessments.service import AssessmentService
    from opteranova.knowledge_graph.service import KnowledgeGraphService

    assessments = InMemoryAssessmentRepository()
    graphs = InMemoryKnowledgeGraphRepository()
    workflow = AssessmentWorkflow(AssessmentService(assessments), KnowledgeGraphService(ontology, graphs))
    assessment = workflow.create("org_1", ontology)
    workflow.start(assessment.id)
    sources = InMemorySourceContentRepository()
    source = SourceContent(id="source_1", assessment_id=assessment.id, source_type=SourceType.DOCUMENT,
        source_reference="document:brief.txt", content="A passage", retrieved_at=datetime.now(UTC))
    sources.save(source)
    evidence = InMemoryEvidenceRepository()
    assertions = InMemoryAssertionRepository()
    boundary = ApplicationExtractionBoundary(ontology, assessments, sources, evidence, assertions, graphs)
    return boundary, assessment.id, graphs, evidence, assertions


def test_boundary_persists_valid_entities_and_evidence(boundary_context, ontology):
    boundary, assessment_id, graphs, evidence_repo, _ = boundary_context
    entity_type = ontology.entities[0].id
    entity = CompanyEntity(id="entity_1", canonical_type=entity_type, name="Example", created_at=datetime.now(UTC), updated_at=datetime.now(UTC))
    from opteranova.ontology.models import Evidence
    item = Evidence(id="evidence_1", source_id="source_1", source_type="document", source_reference="document:brief.txt", content="A passage", retrieved_at=datetime.now(UTC))

    boundary.submit(assessment_id, ExtractionResult(entities=[entity], evidence=[item]))
    graph = graphs.get_by_assessment_id(assessment_id)
    assert graph is not None and graph.entities == [entity]
    assert evidence_repo.get_by_id("evidence_1") == item


def test_invalid_result_does_not_partially_persist(boundary_context, ontology):
    boundary, assessment_id, graphs, evidence_repo, _ = boundary_context
    entity = CompanyEntity(id="entity_1", canonical_type="unknown", name="Bad", created_at=datetime.now(UTC), updated_at=datetime.now(UTC))
    from opteranova.ontology.models import Evidence
    item = Evidence(id="evidence_1", source_id="other_source", source_type="document", source_reference="other", content="bad", retrieved_at=datetime.now(UTC))

    with pytest.raises(ValueError):
        boundary.submit(assessment_id, ExtractionResult(entities=[entity], evidence=[item]))
    graph = graphs.get_by_assessment_id(assessment_id)
    assert graph is not None and graph.entities == []
    assert evidence_repo.get_by_id("evidence_1") is None


def test_unknown_assessment_is_rejected(boundary_context):
    boundary, _, _, _, _ = boundary_context
    with pytest.raises(ValueError, match="does not exist"):
        boundary.submit("missing", ExtractionResult())


def test_identical_repeated_submission_is_idempotent(boundary_context, ontology):
    boundary, assessment_id, graphs, evidence_repo, _ = boundary_context
    entity = CompanyEntity(id="entity_1", canonical_type=ontology.entities[0].id, name="Example", created_at=datetime.now(UTC), updated_at=datetime.now(UTC))
    result = ExtractionResult(entities=[entity])
    boundary.submit(assessment_id, result)
    boundary.submit(assessment_id, result)
    graph = graphs.get_by_assessment_id(assessment_id)
    assert graph is not None and len(graph.entities) == 1


def test_conflicting_existing_entity_is_rejected(boundary_context, ontology):
    boundary, assessment_id, graphs, _, _ = boundary_context
    original = CompanyEntity(id="entity_1", canonical_type=ontology.entities[0].id, name="Original", created_at=datetime.now(UTC), updated_at=datetime.now(UTC))
    boundary.submit(assessment_id, ExtractionResult(entities=[original]))
    conflicting = original.model_copy(update={"name": "Different"})
    with pytest.raises(ValueError, match="Conflicting entity"):
        boundary.submit(assessment_id, ExtractionResult(entities=[conflicting]))
