"""Application boundary for a future business knowledge extraction agent.

The agent supplies structured candidates; the application remains responsible
for validation and persistence. No model provider or orchestration is implied.
"""
from typing import Protocol
from opteranova.ontology.models import Assertion, Evidence, KnowledgeGap, OntologyDefinition
from opteranova.ingestion.models import SourceContent
from opteranova.knowledge_graph.models import CompanyKnowledgeGraph, CompanyEntity, CompanyRelationship

class ExtractionInput(Protocol):
    assessment_id: str
    ontology: OntologyDefinition
    sources: list[SourceContent]
    graph: CompanyKnowledgeGraph | None

class ExtractionResult:
    def __init__(self, entities: list[CompanyEntity] | None = None, relationships: list[CompanyRelationship] | None = None, assertions: list[Assertion] | None = None, evidence: list[Evidence] | None = None, knowledge_gaps: list[KnowledgeGap] | None = None) -> None:
        self.entities = entities or []
        self.relationships = relationships or []
        self.assertions = assertions or []
        self.evidence = evidence or []
        self.knowledge_gaps = knowledge_gaps or []

class ExtractionBoundary(Protocol):
    def submit(self, assessment_id: str, result: ExtractionResult) -> None: ...
