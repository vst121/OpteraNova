from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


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
