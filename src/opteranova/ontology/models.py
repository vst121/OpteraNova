from enum import Enum
from typing import Literal
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    """Base model that rejects unknown fields."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class AttributeType(str, Enum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATETIME = "datetime"


class Cardinality(str, Enum):
    ONE_TO_ONE = "one_to_one"
    ONE_TO_MANY = "one_to_many"
    MANY_TO_ONE = "many_to_one"
    MANY_TO_MANY = "many_to_many"


class OntologyStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    DEPRECATED = "deprecated"


class OntologyScope(str, Enum):
    HYBRID = "hybrid"
    CORE = "core"
    EXTENDED = "extended"


class ModelingApproach(str, Enum):
    PROGRESSIVE = "progressive"


class IdentityStrategy(str, Enum):
    HYBRID = "hybrid"


class OntologyCompatibility(StrictModel):
    minimum_runtime_version: str


class OntologyMetadata(StrictModel):
    id: str
    name: str
    version: str
    status: OntologyStatus
    description: str
    scope: OntologyScope
    modeling_approach: ModelingApproach
    identity_strategy: IdentityStrategy
    language: str
    compatibility: OntologyCompatibility
    domains: list[str] = Field(min_length=1)


class DomainDefinition(StrictModel):
    id: str
    name: str
    description: str


class AttributeDefinition(StrictModel):
    id: str
    type: AttributeType
    required: bool = False


class EntityDefinition(StrictModel):
    id: str
    name: str
    domain: str
    description: str
    attributes: list[AttributeDefinition] = Field(
        default_factory=list
    )


class RelationshipDefinition(StrictModel):
    id: str
    name: str
    domain: str
    source: str
    target: str
    cardinality: Cardinality
    description: str


class OntologyDefinition(StrictModel):
    metadata: OntologyMetadata
    domains: list[DomainDefinition]
    entities: list[EntityDefinition]
    relationships: list[RelationshipDefinition]

class EpistemicStatus(str, Enum):
    CONFIRMED = "confirmed"
    INFERRED = "inferred"
    HYPOTHESIS = "hypothesis"


class ReviewStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class EvidenceRelationType(str, Enum):
    SUPPORTS = "supports"
    CHALLENGES = "challenges"


class KnowledgeGapPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class KnowledgeGapStatus(str, Enum):
    OPEN = "open"
    RESOLVED = "resolved"
    DEFERRED = "deferred"


class PredicateType(str, Enum):
    RELATIONSHIP = "relationship"
    ATTRIBUTE = "attribute"


class AssertionObject(StrictModel):
    type: str
    value: str | int | float | bool | datetime | dict | list


class Assertion(StrictModel):
    id: str

    # Company-specific entity instance ID
    subject_id: str

    # Canonical entity type ID
    subject_type: str

    predicate: str
    predicate_type: PredicateType

    object: AssertionObject

    epistemic_status: EpistemicStatus
    review_status: ReviewStatus = ReviewStatus.PENDING
    reviewed_by: str | None = None

    confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
    )

    evidence_ids: list[str] = Field(default_factory=list)

    valid_from: datetime | None = None
    valid_until: datetime | None = None

    created_at: datetime
    updated_at: datetime

    @model_validator(mode="after")
    def validate_validity_period(self):
        if (
            self.valid_from is not None
            and self.valid_until is not None
            and self.valid_until < self.valid_from
        ):
            raise ValueError(
                "valid_until cannot be earlier than valid_from"
            )

        return self


class Evidence(StrictModel):
    id: str
    source_id: str

    source_type: str
    source_reference: str
    location: str | None = None

    content: str = Field(min_length=1)

    retrieved_at: datetime
    content_hash: str | None = None


class AssertionEvidenceLink(StrictModel):
    assertion_id: str
    evidence_id: str
    relation: EvidenceRelationType


class KnowledgeGap(StrictModel):
    id: str
    subject_id: str | None = None
    question: str
    reason: str | None = None
    priority: KnowledgeGapPriority = KnowledgeGapPriority.MEDIUM
    status: KnowledgeGapStatus = KnowledgeGapStatus.OPEN
    created_at: datetime
    updated_at: datetime
