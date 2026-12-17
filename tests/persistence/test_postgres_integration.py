from datetime import UTC, datetime
import socket

import pytest

from opteranova.assessments.service import AssessmentService
from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.persistence import create_postgres_repositories
from opteranova.agent_boundary import ExtractionResult
from opteranova.knowledge_graph.models import CompanyEntity
from opteranova.ontology.models import Evidence
from opteranova.agent import ExtractionCoordinator, ExtractionInput, ExtractionMaterializer, ExtractionOutput, FakeStructuredModel


def _postgres_available() -> bool:
    try:
        with socket.create_connection(("127.0.0.1", 5439), timeout=0.5):
            return True
    except OSError:
        return False


@pytest.mark.skipif(not _postgres_available(), reason="PostgreSQL Docker service is not running")
def test_postgres_assessment_and_source_round_trip():
    repositories = create_postgres_repositories(
        "postgresql+psycopg://opteranova:opteranova_dev@localhost:5439/opteranova"
    )
    service = AssessmentService(repositories.assessments)
    # Use a minimal ontology-like object only for the service's metadata access.
    class Metadata:
        id = "opteranova.business"
        version = "0.1.0"
    class Ontology:
        metadata = Metadata()

    assessment = service.create("org_integration", Ontology())
    source = SourceContent(
        id="source_integration",
        assessment_id=assessment.id,
        source_type=SourceType.COMPANY_PROFILE,
        source_reference="company-profile:integration",
        content="Integration test source",
        retrieved_at=datetime.now(UTC),
    )
    repositories.sources.save(source)

    assert repositories.assessments.get_by_id(assessment.id) == assessment
    assert repositories.sources.get_by_id(source.id) == source

    repositories.assessments.delete(assessment.id)


@pytest.mark.skipif(not _postgres_available(), reason="PostgreSQL Docker service is not running")
def test_postgres_extraction_boundary_rolls_back_before_graph_commit(ontology):
    from opteranova.persistence.application import create_postgres_application

    app = create_postgres_application(
        "postgresql+psycopg://opteranova:opteranova_dev@localhost:5439/opteranova",
        ontology,
    )
    assessment = app.assessment_workflow.create("org_rollback", ontology)
    app.assessment_workflow.start(assessment.id)
    source = SourceContent(id="source_rollback", assessment_id=assessment.id, source_type=SourceType.DOCUMENT,
        source_reference="document:rollback.txt", content="rollback source", retrieved_at=datetime.now(UTC))
    app.repositories.sources.save(source)
    entity = CompanyEntity(id="entity_rollback", canonical_type="organization", name="Rollback Org",
        created_at=datetime.now(UTC), updated_at=datetime.now(UTC))
    evidence = Evidence(id="evidence_rollback", source_id=source.id, source_type="document",
        source_reference=source.source_reference, content="rollback passage", retrieved_at=datetime.now(UTC))

    original_save = app.repositories.graphs.save
    app.repositories.graphs.save = lambda graph: (_ for _ in ()).throw(RuntimeError("simulated graph failure"))
    try:
        with pytest.raises(RuntimeError, match="simulated graph failure"):
            app.extraction_boundary.submit(assessment.id, ExtractionResult(entities=[entity], evidence=[evidence]))
    finally:
        app.repositories.graphs.save = original_save

    assert app.repositories.evidence.get_by_id(evidence.id) is None
    assert app.repositories.graphs.get_by_assessment_id(assessment.id).entities == []
    app.repositories.assessments.delete(assessment.id)


@pytest.mark.skipif(not _postgres_available(), reason="PostgreSQL Docker service is not running")
def test_postgres_fake_extraction_vertical_slice(ontology):
    from opteranova.persistence.application import create_postgres_application

    app = create_postgres_application(
        "postgresql+psycopg://opteranova:opteranova_dev@localhost:5439/opteranova", ontology
    )
    assessment = app.assessment_workflow.create("org_vertical", ontology)
    app.assessment_workflow.start(assessment.id)
    source = SourceContent(id="source_vertical", assessment_id=assessment.id, source_type=SourceType.WEBSITE,
        source_reference="https://example.com", content="Example company", retrieved_at=datetime.now(UTC))
    app.repositories.sources.save(source)
    timestamp = "2026-01-01T00:00:00Z"
    output = ExtractionOutput(
        entities=[{"id": "entity_vertical", "canonical_type": "organization", "name": "Example", "created_at": timestamp, "updated_at": timestamp}],
        evidence=[{"id": "evidence_vertical", "source_id": source.id, "source_type": "website", "source_reference": source.source_reference, "content": "Example company", "retrieved_at": timestamp}],
    )
    extracted = ExtractionCoordinator(FakeStructuredModel(output)).extract(
        ExtractionInput(assessment_id=assessment.id, ontology=ontology, sources=[source])
    )
    result = ExtractionMaterializer().materialize(extracted)
    app.extraction_boundary.submit(assessment.id, result)

    graph = app.repositories.graphs.get_by_assessment_id(assessment.id)
    assert graph is not None
    assert graph.entities[0].id == "entity_vertical"
    assert app.repositories.evidence.get_by_id("evidence_vertical") is not None
    app.repositories.assessments.delete(assessment.id)
