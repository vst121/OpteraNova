
from datetime import datetime
from enum import Enum

from pydantic import Field, model_validator

from opteranova.ontology.models import ReviewStatus, StrictModel


class AssessmentStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class CompanyEntity(StrictModel):
    id: str
    canonical_type: str
    name: str
    description: str | None = None
    attributes: dict[str, object] = Field(default_factory=dict)
    review_status: ReviewStatus = ReviewStatus.PENDING
    reviewed_by: str | None = None
    created_at: datetime
    updated_at: datetime


class CompanyRelationship(StrictModel):
    id: str
    canonical_type: str
    source_entity_id: str
    target_entity_id: str
    created_at: datetime

    @model_validator(mode="after")
    def validate_endpoints(self):
        if self.source_entity_id == self.target_entity_id:
            raise ValueError(
                "A relationship cannot connect an entity to itself."
            )
        return self


class CompanyAssessment(StrictModel):
    id: str
    organization_entity_id: str
    ontology_id: str
    ontology_version: str
    status: AssessmentStatus = AssessmentStatus.DRAFT
    started_at: datetime | None = None
    completed_at: datetime | None = None

    @model_validator(mode="after")
    def validate_completion(self):
        if self.status == AssessmentStatus.IN_PROGRESS:
            if self.started_at is None:
                raise ValueError(
                    "started_at is required for in-progress assessments."
                )

        if self.status == AssessmentStatus.COMPLETED:
            if self.started_at is None:
                raise ValueError(
                    "started_at is required for completed assessments."
                )

            if self.completed_at is None:
                raise ValueError(
                    "completed_at is required for completed assessments."
                )

        if (
            self.completed_at is not None
            and self.started_at is not None
            and self.completed_at < self.started_at
        ):
            raise ValueError(
                "completed_at cannot be earlier than started_at."
            )

        return self

class CompanyKnowledgeGraph(StrictModel):
    id: str
    assessment_id: str
    entities: list[CompanyEntity] = Field(default_factory=list)
    relationships: list[CompanyRelationship] = Field(default_factory=list)
    assertions: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)
    knowledge_gaps: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="after")
    def validate_graph_references(self):
        entity_ids = {entity.id for entity in self.entities}

        if len(entity_ids) != len(self.entities):
            raise ValueError("Duplicate entity IDs in knowledge graph.")

        relationship_ids = [
            relationship.id for relationship in self.relationships
        ]

        if len(set(relationship_ids)) != len(relationship_ids):
            raise ValueError("Duplicate relationship IDs in knowledge graph.")

        for relationship in self.relationships:
            if relationship.source_entity_id not in entity_ids:
                raise ValueError(
                    f"Unknown source entity: {relationship.source_entity_id}"
                )

            if relationship.target_entity_id not in entity_ids:
                raise ValueError(
                    f"Unknown target entity: {relationship.target_entity_id}"
                )

        return self
