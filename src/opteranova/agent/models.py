from datetime import datetime
from pydantic import Field, model_validator
from opteranova.ontology.models import StrictModel, OntologyDefinition
from opteranova.knowledge_graph.models import CompanyKnowledgeGraph
from opteranova.ingestion.models import SourceContent
from .source_context import SourceContext

class ExtractionInput(StrictModel):
    assessment_id: str = Field(min_length=1)
    ontology: OntologyDefinition
    sources: list[SourceContent] = Field(default_factory=list)
    source_contexts: list[SourceContext] = Field(default_factory=list)
    graph: CompanyKnowledgeGraph | None = None

class EntityCandidate(StrictModel):
    id: str
    canonical_type: str
    name: str
    description: str | None = None
    attributes: dict[str, object] = Field(default_factory=dict)
    @model_validator(mode="before")
    @classmethod
    def accept_provider_type(cls, value):
        if isinstance(value, dict) and "canonical_type" not in value and "type" in value:
            value = {**value, "canonical_type": value["type"]}
        return value

class RelationshipCandidate(StrictModel):
    id: str
    canonical_type: str
    source_entity_id: str
    target_entity_id: str
    @model_validator(mode="before")
    @classmethod
    def accept_provider_endpoints(cls, value):
        if isinstance(value, dict):
            value = {**value, "canonical_type": value.get("canonical_type", value.get("type")), "source_entity_id": value.get("source_entity_id", value.get("source")), "target_entity_id": value.get("target_entity_id", value.get("target"))}
        return value

class EvidenceCandidate(StrictModel):
    id: str
    source_id: str
    source_type: str
    source_reference: str
    location: str | None = None
    content: str
    retrieved_at: datetime

class ExtractionOutput(StrictModel):
    """Provider-facing structured envelope; application validation remains authoritative."""
    entities: list[EntityCandidate] = Field(default_factory=list)
    relationships: list[RelationshipCandidate] = Field(default_factory=list)
    assertions: list[dict[str, object]] = Field(default_factory=list)
    evidence: list[EvidenceCandidate] = Field(default_factory=list)
    knowledge_gaps: list[dict[str, object]] = Field(default_factory=list)
