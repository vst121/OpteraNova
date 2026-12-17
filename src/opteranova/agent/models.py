from pydantic import Field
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

class ExtractionOutput(StrictModel):
    """Provider-facing structured envelope; application validation remains authoritative."""
    entities: list[dict[str, object]] = Field(default_factory=list)
    relationships: list[dict[str, object]] = Field(default_factory=list)
    assertions: list[dict[str, object]] = Field(default_factory=list)
    evidence: list[dict[str, object]] = Field(default_factory=list)
    knowledge_gaps: list[dict[str, object]] = Field(default_factory=list)
