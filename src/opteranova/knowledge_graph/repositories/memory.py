
from opteranova.knowledge_graph.models import CompanyKnowledgeGraph


class InMemoryKnowledgeGraphRepository:
    def __init__(self) -> None:
        self._graphs: dict[str, CompanyKnowledgeGraph] = {}

    def save(self, graph: CompanyKnowledgeGraph) -> None:
        self._graphs[graph.id] = graph

    def get_by_id(
        self,
        graph_id: str,
    ) -> CompanyKnowledgeGraph | None:
        return self._graphs.get(graph_id)

    def get_by_assessment_id(
        self,
        assessment_id: str,
    ) -> CompanyKnowledgeGraph | None:
        return next(
            (
                graph
                for graph in self._graphs.values()
                if graph.assessment_id == assessment_id
            ),
            None,
        )
