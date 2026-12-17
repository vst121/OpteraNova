
from datetime import UTC, datetime

import pytest

from opteranova.assessments.repositories.memory import (
    InMemoryAssessmentRepository,
)
from opteranova.assessments.service import AssessmentService
from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.ingestion.repositories.memory import (
    InMemorySourceContentRepository,
)
from opteranova.ingestion.service import SourceContentService
from opteranova.ingestion.workflow import IngestionWorkflow
from opteranova.knowledge_graph.models import AssessmentStatus
from opteranova.ontology.loader import load_ontology
from opteranova.ingestion.adapters.company_profile import (
    CompanyProfileAdapter,
)
from opteranova.ingestion.document_content import DocumentContent
from opteranova.knowledge_graph.models import AssessmentStatus
from opteranova.ingestion.website_content import WebsiteContent

@pytest.fixture
def workflow():
    project_root = __import__("pathlib").Path(__file__).resolve().parents[2]
    ontology = load_ontology(project_root / "ontology" / "core")

    assessment_repository = InMemoryAssessmentRepository()
    assessment_service = AssessmentService(assessment_repository)

    assessment = assessment_service.create(
        organization_entity_id="org_001",
        ontology=ontology,
    )

    assessment = assessment_service.start(assessment.id)

    source_repository = InMemorySourceContentRepository()
    source_service = SourceContentService(source_repository)

    return IngestionWorkflow(
        source_service=source_service,
        assessment_repository=assessment_repository,
        company_profile_adapter=CompanyProfileAdapter(),
    ), assessment


@pytest.fixture
def source():
    return SourceContent(
        id="source_001",
        assessment_id="assessment_001",
        source_type=SourceType.WEBSITE,
        source_reference="https://example.com",
        title="Company Website",
        content="Company information.",
        retrieved_at=datetime.now(UTC),
    )


def test_ingest_source(workflow, source):
    ingestion, assessment = workflow
    source = source.model_copy(
        update={"assessment_id": assessment.id}
    )

    ingestion.ingest(source)

    assert ingestion.get_source(source.id) == source


def test_ingest_rejects_unknown_assessment(workflow, source):
    ingestion, _ = workflow

    with pytest.raises(ValueError, match="does not exist"):
        ingestion.ingest(source)


def test_get_source_returns_none_for_unknown_id(workflow):
    ingestion, _ = workflow

    assert ingestion.get_source("unknown") is None


def test_get_sources_by_assessment_id(workflow, source):
    ingestion, assessment = workflow
    source = source.model_copy(
        update={"assessment_id": assessment.id}
    )

    ingestion.ingest(source)

    second_source = source.model_copy(
        update={
            "id": "source_002",
            "source_reference": "https://example.com/about",
        }
    )
    ingestion.ingest(second_source)

    result = ingestion.get_sources(assessment.id)

    assert len(result) == 2


def test_get_sources_returns_empty_list_for_unknown_assessment(workflow):
    ingestion, _ = workflow

    assert ingestion.get_sources("unknown") == []


def test_ingest_rejects_draft_assessment(workflow, source):
    ingestion, assessment = workflow

    assessment_repository = ingestion._assessment_repository
    draft_assessment = assessment.model_copy(
        update={
            "status": AssessmentStatus.DRAFT,
            "started_at": None,
        }
    )
    assessment_repository.save(draft_assessment)

    source = source.model_copy(
        update={"assessment_id": assessment.id}
    )

    with pytest.raises(ValueError, match="Cannot ingest sources"):
        ingestion.ingest(source)


from opteranova.ingestion.company_profile import CompanyProfile


def test_ingest_company_profile(workflow):
    ingestion, assessment = workflow

    profile = CompanyProfile(
        company_name="Example GmbH",
        industry="Manufacturing",
        products_and_services=["Industrial equipment"],
    )

    source = ingestion.ingest_company_profile(
        profile=profile,
        assessment_id=assessment.id,
    )

    assert source.assessment_id == assessment.id
    assert source.source_type.value == "company_profile"
    assert ingestion.get_source(source.id) == source


def test_ingest_company_profile_rejects_unknown_assessment(workflow):
    ingestion, _ = workflow

    profile = CompanyProfile(company_name="Example GmbH")

    with pytest.raises(ValueError, match="does not exist"):
        ingestion.ingest_company_profile(
            profile=profile,
            assessment_id="unknown",
        )


def test_ingest_document(workflow):
    ingestion, assessment = workflow

    document = DocumentContent(
        filename="company-report.pdf",
        content="Company information.",
        media_type="application/pdf",
    )

    source = ingestion.ingest_document(
        document=document,
        assessment_id=assessment.id,
    )

    assert source.assessment_id == assessment.id
    assert source.source_type.value == "document"
    assert source.source_reference == "document:company-report.pdf"
    assert source.title == "company-report.pdf"
    assert source.content == "Company information."


def test_ingest_document_persists_source(workflow):
    ingestion, assessment = workflow

    document = DocumentContent(
        filename="report.txt",
        content="Business overview.",
    )

    source = ingestion.ingest_document(
        document=document,
        assessment_id=assessment.id,
    )

    assert ingestion.get_source(source.id) == source


def test_ingest_document_rejects_non_active_assessment(workflow):
    ingestion, assessment = workflow

    draft_assessment = assessment.model_copy(
        update={
            "status": AssessmentStatus.DRAFT,
            "started_at": None,
        }
    )
    ingestion._assessment_repository.save(draft_assessment)

    document = DocumentContent(
        filename="report.txt",
        content="Business overview.",
    )

    with pytest.raises(ValueError, match="Cannot ingest sources"):
        ingestion.ingest_document(
            document=document,
            assessment_id=draft_assessment.id,
        )


def test_ingest_website(workflow):
    ingestion, assessment = workflow

    website = WebsiteContent(
        website_url="https://example.com",
        title="Example Company",
        content="Company website information.",
    )

    source = ingestion.ingest_website(
        website=website,
        assessment_id=assessment.id,
    )

    assert source.assessment_id == assessment.id
    assert source.source_type.value == "website"
    assert source.source_reference == "https://example.com/"
    assert source.title == "Example Company"
    assert source.content == "Company website information."
    assert ingestion.get_source(source.id) == source


def test_ingest_website_rejects_unknown_assessment(workflow):
    ingestion, _ = workflow

    website = WebsiteContent(
        website_url="https://example.com",
        content="Company website information.",
    )

    with pytest.raises(ValueError, match="does not exist"):
        ingestion.ingest_website(
            website=website,
            assessment_id="unknown",
        )
