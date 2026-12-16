
from opteranova.knowledge_graph.models import CompanyKnowledgeGraph
from opteranova.knowledge_graph.repositories.base import (
    KnowledgeGraphRepository,
)
from opteranova.knowledge_graph.validator import validate_knowledge_graph
from opteranova.ontology.models import OntologyDefinition


class KnowledgeGraphService:
    def __init__(
        self,
        ontology: OntologyDefinition,
        repository: KnowledgeGraphRepository,
    ) -> None:
        self._ontology = ontology
        self._repository = repository

    def save(self, graph: CompanyKnowledgeGraph) -> None:
        validate_knowledge_graph(self._ontology, graph)
        self._repository.save(graph)

    def get_by_id(
        self,
        graph_id: str,
    ) -> CompanyKnowledgeGraph | None:
        return self._repository.get_by_id(graph_id)

    def get_by_assessment_id(
        self,
        assessment_id: str,
    ) -> CompanyKnowledgeGraph | None:
        return self._repository.get_by_assessment_id(assessment_id)
