from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from pathlib import Path

from opteranova.assessments.repositories.memory import InMemoryAssessmentRepository
from opteranova.assessments.service import AssessmentService
from opteranova.knowledge_graph.models import CompanyAssessment
from opteranova.ontology.loader import load_ontology


class CreateAssessmentRequest(BaseModel):
    organization_entity_id: str = Field(min_length=1)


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


def create_app() -> FastAPI:
    app = FastAPI(title="OpteraNova API", version="0.1.0")
    repository = InMemoryAssessmentRepository()
    service = AssessmentService(repository)
    ontology = load_ontology(Path(__file__).resolve().parents[3] / "ontology" / "core")

    @app.post("/assessments", response_model=AssessmentResponse, status_code=201)
    def create_assessment(request: CreateAssessmentRequest) -> AssessmentResponse:
        assessment = service.create(request.organization_entity_id, ontology)
        return AssessmentResponse.from_model(assessment)

    @app.get("/assessments/{assessment_id}", response_model=AssessmentResponse)
    def get_assessment(assessment_id: str) -> AssessmentResponse:
        assessment = repository.get_by_id(assessment_id)
        if assessment is None:
            raise HTTPException(status_code=404, detail="Assessment not found")
        return AssessmentResponse.from_model(assessment)

    return app


app = create_app()
