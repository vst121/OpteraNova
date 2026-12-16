
from typing import Protocol

from opteranova.knowledge_graph.models import CompanyKnowledgeGraph


class KnowledgeGraphRepository(Protocol):
    def save(
        self,
        graph: CompanyKnowledgeGraph,
    ) -> None:
        ...

    def get_by_id(
        self,
        graph_id: str,
    ) -> CompanyKnowledgeGraph | None:
        ...

    def get_by_assessment_id(
        self,
        assessment_id: str,
    ) -> CompanyKnowledgeGraph | None:
        ...
