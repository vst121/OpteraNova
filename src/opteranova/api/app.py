from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from pathlib import Path
import os
import tempfile
from pathlib import Path as FilePath
from datetime import UTC, datetime
from fastapi import File, UploadFile
from fastapi.responses import HTMLResponse

from opteranova.assessments.repositories.memory import InMemoryAssessmentRepository
from opteranova.assessments.service import AssessmentService
from opteranova.assessments.workflow import AssessmentWorkflow
from opteranova.knowledge_graph.models import CompanyAssessment, CompanyKnowledgeGraph
from opteranova.knowledge_graph.models import AssessmentStatus
from opteranova.ontology.models import KnowledgeGap, KnowledgeGapStatus, ReviewStatus
from opteranova.ontology.models import Assertion, Evidence
from opteranova.assertions.repositories.base import AssertionRepository
from opteranova.assertions.repositories.memory import InMemoryAssertionRepository
from opteranova.evidence.repositories.base import EvidenceRepository
from opteranova.evidence.repositories.memory import InMemoryEvidenceRepository
from opteranova.knowledge_graph.repositories.memory import InMemoryKnowledgeGraphRepository
from opteranova.knowledge_graph.service import KnowledgeGraphService
from opteranova.ontology.loader import load_ontology
from opteranova.assessments.repositories.base import AssessmentRepository
from opteranova.knowledge_graph.repositories.base import KnowledgeGraphRepository
from opteranova.knowledge_gaps.repositories.base import KnowledgeGapRepository
from opteranova.knowledge_gaps.repositories.memory import InMemoryKnowledgeGapRepository
from opteranova.ingestion.company_profile import CompanyProfile
from opteranova.ingestion.document_content import DocumentContent
from opteranova.ingestion.website_content import WebsiteContent
from opteranova.ingestion.repositories.base import SourceContentRepository
from opteranova.ingestion.repositories.memory import InMemorySourceContentRepository
from opteranova.ingestion.service import SourceContentService
from opteranova.ingestion.workflow import IngestionWorkflow
from opteranova.ingestion.adapters.company_profile import CompanyProfileAdapter
from opteranova.ingestion.adapters.document import DocumentContentAdapter
from opteranova.ingestion.adapters.website import WebsiteContentAdapter
from opteranova.ingestion.processing import WebsiteProcessor
from opteranova.ingestion.processing import DocumentProcessor
from opteranova.opportunities.models import (
    Opportunity,
    TransformationProposal,
    opportunities_from_gaps,
    proposal_from_opportunity,
)
from opteranova.persistence.application import create_postgres_application


class CreateAssessmentRequest(BaseModel):
    organization_entity_id: str = Field(min_length=1)


class WebsiteFetchRequest(BaseModel):
    website_url: str = Field(min_length=1)


MAX_UPLOAD_BYTES = 5_000_000


class SourceResponse(BaseModel):
    id: str
    assessment_id: str
    source_type: str
    source_reference: str
    title: str | None = None


class SourceDetailResponse(SourceResponse):
    content: str
    retrieved_at: datetime
    metadata: dict[str, object] = Field(default_factory=dict)


class KnowledgeGapStatusUpdate(BaseModel):
    status: KnowledgeGapStatus


class ReviewDecision(BaseModel):
    status: ReviewStatus
    reviewed_by: str = Field(min_length=1)


class AssessmentResponse(BaseModel):
    id: str
    organization_entity_id: str
    ontology_id: str
    ontology_version: str
    status: str

    @classmethod
    def from_model(cls, assessment: CompanyAssessment) -> "AssessmentResponse":
        return cls(
            id=assessment.id,
            organization_entity_id=assessment.organization_entity_id,
            ontology_id=assessment.ontology_id,
            ontology_version=assessment.ontology_version,
            status=assessment.status.value,
        )


class AssessmentReviewResponse(AssessmentResponse):
    graph_id: str | None = None
    entity_count: int = 0
    relationship_count: int = 0
    assertion_count: int = 0
    evidence_count: int = 0
    knowledge_gap_count: int = 0
    opportunity_count: int = 0
    transformation_proposal_count: int = 0


def create_app(
    assessment_repository: AssessmentRepository | None = None,
    graph_repository: KnowledgeGraphRepository | None = None,
    knowledge_gap_repository: KnowledgeGapRepository | None = None,
    source_repository: SourceContentRepository | None = None,
    assertion_repository: AssertionRepository | None = None,
    evidence_repository: EvidenceRepository | None = None,
) -> FastAPI:
    app = FastAPI(title="OpteraNova API", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ui", response_class=HTMLResponse)
    def ui() -> str:
        return """<!doctype html>
<html><head><meta charset="utf-8"><title>OpteraNova MVP</title>
<style>body{font-family:system-ui;max-width:900px;margin:2rem auto;padding:0 1rem}button{margin:.25rem;padding:.5rem}section{border:1px solid #ddd;padding:1rem;margin:1rem 0}pre{white-space:pre-wrap;background:#f6f6f6;padding:1rem}</style></head>
<body><h1>OpteraNova</h1><p>Business discovery MVP</p>
<section><h2>Create assessment</h2><input id="org" placeholder="Organization ID"><button onclick="createAssessment()">Create</button></section>
<section><h2>Assessments</h2><button onclick="loadAssessments()">Refresh</button><div id="assessments"></div></section>
<section><h2>Sources</h2><input id="sourceAssessment" placeholder="Assessment ID"><input id="company" placeholder="Company name"><button onclick="addProfile()">Add profile</button><input id="website" placeholder="https://example.com"><button onclick="fetchWebsite()">Fetch website</button><button onclick="loadSources()">List sources</button><pre id="sources"></pre></section>
<section><h2>Review</h2><pre id="output">Select an assessment.</pre></section>
<script>
async function api(url, options){const r=await fetch(url,options);const data=await r.json();if(!r.ok)throw Error(data.detail||r.status);return data}
async function createAssessment(){const organization_entity_id=document.getElementById('org').value;await api('/assessments',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({organization_entity_id})});loadAssessments()}
async function loadAssessments(){const items=await api('/assessments');document.getElementById('assessments').innerHTML=items.map(x=>`<div><b>${x.organization_entity_id}</b> — ${x.status} <button onclick="start('${x.id}')">Start</button><button onclick="review('${x.id}')">Review</button></div>`).join('')||'No assessments.'}
async function start(id){await api('/assessments/'+id+'/start',{method:'POST'});loadAssessments()}
async function addProfile(){const id=document.getElementById('sourceAssessment').value;await api('/assessments/'+id+'/sources/company-profile',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({company_name:document.getElementById('company').value})});loadSources()}
async function fetchWebsite(){const id=document.getElementById('sourceAssessment').value;await api('/assessments/'+id+'/sources/website/fetch',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({website_url:document.getElementById('website').value})});loadSources()}
async function loadSources(){const id=document.getElementById('sourceAssessment').value;const data=await api('/assessments/'+id+'/sources');document.getElementById('sources').textContent=JSON.stringify(data,null,2)}
async function review(id){const data={review:await api('/assessments/'+id+'/review'),opportunities:await api('/assessments/'+id+'/opportunities'),proposals:await api('/assessments/'+id+'/transformation-proposals')};document.getElementById('output').textContent=JSON.stringify(data,null,2)}
loadAssessments();
</script></body></html>"""

    @app.get("/ready")
    def ready() -> dict[str, str]:
        storage = "postgresql" if assessment_repository is not None else "memory"
        return {"status": "ready", "storage": storage}

    repository = assessment_repository or InMemoryAssessmentRepository()
    service = AssessmentService(repository)
    ontology = load_ontology(Path(__file__).resolve().parents[3] / "ontology" / "core")
    graph_store = graph_repository or InMemoryKnowledgeGraphRepository()
    gap_store = knowledge_gap_repository or InMemoryKnowledgeGapRepository()
    source_store = source_repository or InMemorySourceContentRepository()
    assertion_store = assertion_repository or InMemoryAssertionRepository()
    evidence_store = evidence_repository or InMemoryEvidenceRepository()
    ingestion = IngestionWorkflow(
        SourceContentService(source_store), repository,
        CompanyProfileAdapter(), DocumentContentAdapter(), WebsiteContentAdapter(),
    )
    graph_service = KnowledgeGraphService(ontology, graph_store)
    workflow = AssessmentWorkflow(service, graph_service)

    @app.post("/assessments", response_model=AssessmentResponse, status_code=201)
    def create_assessment(request: CreateAssessmentRequest) -> AssessmentResponse:
        assessment = workflow.create(request.organization_entity_id, ontology)
        return AssessmentResponse.from_model(assessment)

    @app.get("/assessments", response_model=list[AssessmentResponse])
    def list_assessments(status: AssessmentStatus | None = None) -> list[AssessmentResponse]:
        return [AssessmentResponse.from_model(item) for item in repository.list_all(status)]

    @app.get("/assessments/{assessment_id}", response_model=AssessmentResponse)
    def get_assessment(assessment_id: str) -> AssessmentResponse:
        assessment = repository.get_by_id(assessment_id)
        if assessment is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return AssessmentResponse.from_model(assessment)

    @app.get("/assessments/{assessment_id}/review", response_model=AssessmentReviewResponse)
    def review_assessment(assessment_id: str) -> AssessmentReviewResponse:
        assessment = repository.get_by_id(assessment_id)
        if assessment is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        graph = graph_store.get_by_assessment_id(assessment_id)
        return AssessmentReviewResponse(
            **AssessmentResponse.from_model(assessment).model_dump(),
            graph_id=graph.id if graph else None,
            entity_count=len(graph.entities) if graph else 0,
            relationship_count=len(graph.relationships) if graph else 0,
            assertion_count=len(graph.assertions) if graph else 0,
            evidence_count=len(graph.evidence) if graph else 0,
            knowledge_gap_count=len(graph.knowledge_gaps) if graph else 0,
            opportunity_count=len(graph.knowledge_gaps) if graph else 0,
            transformation_proposal_count=len(graph.knowledge_gaps) if graph else 0,
        )

    @app.get("/assessments/{assessment_id}/knowledge-graph", response_model=CompanyKnowledgeGraph)
    def get_knowledge_graph(assessment_id: str) -> CompanyKnowledgeGraph:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        graph = graph_store.get_by_assessment_id(assessment_id)
        if graph is None:
            raise HTTPException(status_code=404, detail="Knowledge graph not found")
        return graph

    @app.patch("/assessments/{assessment_id}/entities/{entity_id}/review", response_model=CompanyKnowledgeGraph)
    def review_entity(assessment_id: str, entity_id: str, request: ReviewDecision) -> CompanyKnowledgeGraph:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        graph = graph_store.get_by_assessment_id(assessment_id)
        if graph is None:
            raise HTTPException(status_code=404, detail="Knowledge graph not found")
        if not any(item.id == entity_id for item in graph.entities):
            raise HTTPException(status_code=404, detail="Entity not found")
        updated_entities = [
            item.model_copy(update={"review_status": request.status, "reviewed_by": request.reviewed_by})
            if item.id == entity_id else item
            for item in graph.entities
        ]
        updated = graph.model_copy(update={"entities": updated_entities, "updated_at": datetime.now(UTC)})
        graph_store.save(updated)
        return updated

    @app.post("/assessments/{assessment_id}/sources/company-profile", response_model=SourceResponse, status_code=201)
    def ingest_company_profile(assessment_id: str, profile: CompanyProfile) -> SourceResponse:
        try:
            source = ingestion.ingest_company_profile(profile, assessment_id)
        except ValueError as exc:
            status = 404 if "does not exist" in str(exc) else 409
            raise HTTPException(status_code=status, detail=str(exc)) from exc
        return SourceResponse.model_validate(source.model_dump())

    @app.post("/assessments/{assessment_id}/sources/website", response_model=SourceResponse, status_code=201)
    def ingest_website(assessment_id: str, website: WebsiteContent) -> SourceResponse:
        try:
            source = ingestion.ingest_website(website, assessment_id)
        except ValueError as exc:
            status = 404 if "does not exist" in str(exc) else 409
            raise HTTPException(status_code=status, detail=str(exc)) from exc
        return SourceResponse.model_validate(source.model_dump())

    @app.post("/assessments/{assessment_id}/sources/website/fetch", response_model=SourceResponse, status_code=201)
    def fetch_website(assessment_id: str, request: WebsiteFetchRequest) -> SourceResponse:
        try:
            website = WebsiteProcessor().process(request.website_url)
            source = ingestion.ingest_website(website, assessment_id)
        except ValueError as exc:
            if "does not exist" in str(exc):
                raise HTTPException(status_code=404, detail=str(exc)) from exc
            if "status" in str(exc) or "Cannot ingest" in str(exc):
                raise HTTPException(status_code=409, detail=str(exc)) from exc
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return SourceResponse.model_validate(source.model_dump())

    @app.post("/assessments/{assessment_id}/sources/document", response_model=SourceResponse, status_code=201)
    def ingest_document(assessment_id: str, document: DocumentContent) -> SourceResponse:
        try:
            source = ingestion.ingest_document(document, assessment_id)
        except ValueError as exc:
            status = 404 if "does not exist" in str(exc) else 409
            raise HTTPException(status_code=status, detail=str(exc)) from exc
        return SourceResponse.model_validate(source.model_dump())

    @app.post("/assessments/{assessment_id}/sources/document/upload", response_model=SourceResponse, status_code=201)
    async def upload_document(assessment_id: str, file: UploadFile = File(...)) -> SourceResponse:
        if not file.filename:
            raise HTTPException(status_code=422, detail="A filename is required")
        content = await file.read(MAX_UPLOAD_BYTES + 1)
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Document exceeds the 5 MB size limit")
        temporary_path: FilePath | None = None
        try:
            suffix = FilePath(file.filename).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temporary:
                temporary.write(content)
                temporary_path = FilePath(temporary.name)
            document = DocumentProcessor().process(
                temporary_path,
                media_type=file.content_type,
            ).model_copy(update={"filename": file.filename})
            source = ingestion.ingest_document(document, assessment_id)
        except ValueError as exc:
            if "does not exist" in str(exc):
                raise HTTPException(status_code=404, detail=str(exc)) from exc
            if "Cannot ingest" in str(exc) or "status" in str(exc):
                raise HTTPException(status_code=409, detail=str(exc)) from exc
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
        return SourceResponse.model_validate(source.model_dump())

    @app.get("/assessments/{assessment_id}/sources", response_model=list[SourceResponse])
    def list_sources(assessment_id: str) -> list[SourceResponse]:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return [SourceResponse.model_validate(item.model_dump()) for item in ingestion.get_sources(assessment_id)]

    @app.get("/assessments/{assessment_id}/sources/{source_id}", response_model=SourceDetailResponse)
    def get_source(assessment_id: str, source_id: str) -> SourceDetailResponse:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        source = ingestion.get_source(source_id)
        if source is None or source.assessment_id != assessment_id:
            raise HTTPException(status_code=404, detail="Source not found")
        return SourceDetailResponse.model_validate(source.model_dump(mode="json"))

    @app.get("/assessments/{assessment_id}/opportunities", response_model=list[Opportunity])
    def list_opportunities(assessment_id: str) -> list[Opportunity]:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return opportunities_from_gaps(gap_store.get_by_assessment_id(assessment_id))

    @app.get("/assessments/{assessment_id}/knowledge-gaps", response_model=list[KnowledgeGap])
    def list_knowledge_gaps(assessment_id: str) -> list[KnowledgeGap]:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return gap_store.get_by_assessment_id(assessment_id)

    @app.get("/assessments/{assessment_id}/assertions", response_model=list[Assertion])
    def list_assertions(assessment_id: str) -> list[Assertion]:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return assertion_store.get_by_assessment_id(assessment_id)

    @app.patch("/assessments/{assessment_id}/assertions/{assertion_id}/review", response_model=Assertion)
    def review_assertion(assessment_id: str, assertion_id: str, request: ReviewDecision) -> Assertion:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        assertion = next((item for item in assertion_store.get_by_assessment_id(assessment_id) if item.id == assertion_id), None)
        if assertion is None:
            raise HTTPException(status_code=404, detail="Assertion not found")
        updated = assertion.model_copy(update={"review_status": request.status, "reviewed_by": request.reviewed_by})
        assertion_store.save(assessment_id, updated)
        return updated

    @app.get("/assessments/{assessment_id}/evidence", response_model=list[Evidence])
    def list_evidence(assessment_id: str) -> list[Evidence]:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return evidence_store.get_by_assessment_id(assessment_id)

    @app.get("/assessments/{assessment_id}/knowledge-gaps/{gap_id}", response_model=KnowledgeGap)
    def get_knowledge_gap(assessment_id: str, gap_id: str) -> KnowledgeGap:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        gap = next((item for item in gap_store.get_by_assessment_id(assessment_id) if item.id == gap_id), None)
        if gap is None:
            raise HTTPException(status_code=404, detail="Knowledge gap not found")
        return gap

    @app.patch("/assessments/{assessment_id}/knowledge-gaps/{gap_id}", response_model=KnowledgeGap)
    def update_knowledge_gap(
        assessment_id: str,
        gap_id: str,
        request: KnowledgeGapStatusUpdate,
    ) -> KnowledgeGap:
        gap = get_knowledge_gap(assessment_id, gap_id)
        updated = gap.model_copy(update={"status": request.status, "updated_at": datetime.now(UTC)})
        gap_store.save(assessment_id, updated)
        return updated

    @app.get("/assessments/{assessment_id}/transformation-proposals", response_model=list[TransformationProposal])
    def list_transformation_proposals(assessment_id: str) -> list[TransformationProposal]:
        if repository.get_by_id(assessment_id) is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return [
            proposal_from_opportunity(item)
            for item in opportunities_from_gaps(gap_store.get_by_assessment_id(assessment_id))
        ]

    @app.post("/assessments/{assessment_id}/start", response_model=AssessmentResponse)
    def start_assessment(assessment_id: str) -> AssessmentResponse:
        try:
            return AssessmentResponse.from_model(workflow.start(assessment_id))
        except ValueError as exc:
            if str(exc).startswith("Assessment not found:"):
                raise HTTPException(status_code=404, detail="Assessment not found") from exc
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.post("/assessments/{assessment_id}/complete", response_model=AssessmentResponse)
    def complete_assessment(assessment_id: str) -> AssessmentResponse:
        try:
            return AssessmentResponse.from_model(workflow.complete(assessment_id))
        except ValueError as exc:
            if str(exc).startswith("Assessment not found:"):
                raise HTTPException(status_code=404, detail="Assessment not found") from exc
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    return app


def create_postgres_app(database_url: str) -> FastAPI:
    """Create the HTTP app using the shared PostgreSQL application services."""
    ontology = load_ontology(Path(__file__).resolve().parents[3] / "ontology" / "core")
    application = create_postgres_application(database_url, ontology)
    return create_app(
        assessment_repository=application.repositories.assessments,
        graph_repository=application.repositories.graphs,
        knowledge_gap_repository=application.repositories.knowledge_gaps,
        source_repository=application.repositories.sources,
        assertion_repository=application.repositories.assertions,
        evidence_repository=application.repositories.evidence,
    )


def create_configured_app(database_url: str | None = None) -> FastAPI:
    """Use PostgreSQL when configured; otherwise provide the local MVP app."""
    configured_url = database_url or os.getenv("OPTERANOVA_DATABASE_URL")
    return create_postgres_app(configured_url) if configured_url else create_app()


app = create_configured_app()
