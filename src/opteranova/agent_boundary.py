"""Application boundary for a future business knowledge extraction agent.

The agent supplies structured candidates; the application remains responsible
for validation and persistence. No model provider or orchestration is implied.
"""
from typing import Protocol
from opteranova.ontology.models import Assertion, Evidence, KnowledgeGap, OntologyDefinition
from opteranova.ingestion.models import SourceContent
from opteranova.knowledge_graph.models import CompanyKnowledgeGraph, CompanyEntity, CompanyRelationship
from opteranova.assessments.repositories.base import AssessmentRepository
from opteranova.ingestion.repositories.base import SourceContentRepository
from opteranova.evidence.repositories.base import EvidenceRepository
from opteranova.assertions.repositories.base import AssertionRepository
from opteranova.knowledge_graph.repositories.base import KnowledgeGraphRepository
from opteranova.knowledge_graph.models import AssessmentStatus
from opteranova.knowledge_graph.validator import validate_knowledge_graph
from opteranova.ontology.validator import validate_assertions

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


class ApplicationExtractionBoundary:
    """Validate and persist agent output without knowing how it was produced."""

    def __init__(
        self,
        ontology: OntologyDefinition,
        assessment_repository: AssessmentRepository,
        source_repository: SourceContentRepository,
        evidence_repository: EvidenceRepository,
        assertion_repository: AssertionRepository,
        graph_repository: KnowledgeGraphRepository,
    ) -> None:
        self._ontology = ontology
        self._assessments = assessment_repository
        self._sources = source_repository
        self._evidence = evidence_repository
        self._assertions = assertion_repository
        self._graphs = graph_repository

    def submit(self, assessment_id: str, result: ExtractionResult) -> None:
        assessment = self._assessments.get_by_id(assessment_id)
        if assessment is None:
            raise ValueError(f"Assessment '{assessment_id}' does not exist.")
        if assessment.status != AssessmentStatus.IN_PROGRESS:
            raise ValueError("Extraction results require an in-progress assessment.")

        graph = self._graphs.get_by_assessment_id(assessment_id)
        if graph is None:
            raise ValueError(f"Knowledge graph for assessment '{assessment_id}' does not exist.")
        if graph.assessment_id != assessment_id:
            raise ValueError("Knowledge graph belongs to another assessment.")

        sources = {source.id: source for source in self._sources.get_by_assessment_id(assessment_id)}
        self._validate_unique_ids(result)
        self._validate_entities(result.entities)
        self._validate_evidence(result.evidence, sources)

        entity_map = {entity.id: entity for entity in [*graph.entities, *result.entities]}
        self._validate_relationships(result.relationships, entity_map)
        self._validate_assertions(result.assertions, result.evidence, sources, entity_map)

        existing_entities = {entity.id: entity for entity in graph.entities}
        for entity in result.entities:
            if entity.id in existing_entities and existing_entities[entity.id] != entity:
                raise ValueError(f"Conflicting entity '{entity.id}' already exists.")
        existing_relationships = {relationship.id: relationship for relationship in graph.relationships}
        for relationship in result.relationships:
            if relationship.id in existing_relationships and existing_relationships[relationship.id] != relationship:
                raise ValueError(f"Conflicting relationship '{relationship.id}' already exists.")

        # All validation is complete before the first write.
        for evidence in result.evidence:
            self._evidence.save(evidence)
        for assertion in result.assertions:
            self._assertions.save(assessment_id, assertion)

        merged = graph.model_copy(update={
            "entities": self._merge_by_id(graph.entities, result.entities),
            "relationships": self._merge_by_id(graph.relationships, result.relationships),
            "evidence": list(dict.fromkeys([*graph.evidence, *[item.id for item in result.evidence]])),
            "assertions": list(dict.fromkeys([*graph.assertions, *[item.id for item in result.assertions]])),
            "knowledge_gaps": list(dict.fromkeys([*graph.knowledge_gaps, *[item.id for item in result.knowledge_gaps]])),
        })
        validate_knowledge_graph(self._ontology, merged)
        self._graphs.save(merged)

    def _validate_unique_ids(self, result: ExtractionResult) -> None:
        for name, items in (("entity", result.entities), ("relationship", result.relationships), ("evidence", result.evidence), ("assertion", result.assertions), ("knowledge gap", result.knowledge_gaps)):
            ids = [item.id for item in items]
            if len(ids) != len(set(ids)):
                raise ValueError(f"Duplicate {name} IDs in extraction result.")

    def _validate_entities(self, entities: list[CompanyEntity]) -> None:
        valid = {item.id for item in self._ontology.entities}
        for entity in entities:
            if entity.canonical_type not in valid:
                raise ValueError(f"Unknown entity type '{entity.canonical_type}'.")

    def _validate_evidence(self, evidence: list[Evidence], sources: dict[str, SourceContent]) -> None:
        for item in evidence:
            source = sources.get(item.source_id)
            if source is None:
                raise ValueError(f"Evidence '{item.id}' references an invalid source or assessment.")
            if item.source_type != source.source_type.value or item.source_reference != source.source_reference:
                raise ValueError(f"Evidence '{item.id}' does not preserve its source provenance.")

    def _validate_relationships(self, relationships: list[CompanyRelationship], entities: dict[str, CompanyEntity]) -> None:
        definitions = {item.id: item for item in self._ontology.relationships}
        for relationship in relationships:
            definition = definitions.get(relationship.canonical_type)
            if definition is None:
                raise ValueError(f"Unknown relationship type '{relationship.canonical_type}'.")
            source, target = entities.get(relationship.source_entity_id), entities.get(relationship.target_entity_id)
            if source is None or target is None:
                raise ValueError(f"Relationship '{relationship.id}' references a missing endpoint.")
            if source.canonical_type != definition.source or target.canonical_type != definition.target:
                raise ValueError(f"Relationship '{relationship.id}' has incompatible endpoint types.")

    def _validate_assertions(self, assertions: list[Assertion], evidence: list[Evidence], sources: dict[str, SourceContent], entities: dict[str, CompanyEntity]) -> None:
        validate_assertions(self._ontology, assertions)
        evidence_ids = {item.id for item in evidence}
        for assertion in assertions:
            if assertion.subject_id not in entities:
                raise ValueError(f"Assertion '{assertion.id}' references a missing subject entity.")
            missing = set(assertion.evidence_ids) - evidence_ids
            if missing:
                raise ValueError(f"Assertion '{assertion.id}' references missing evidence: {sorted(missing)}")
            if assertion.predicate_type.value == "relationship" and assertion.object.value not in entities:
                raise ValueError(f"Assertion '{assertion.id}' references a missing object entity.")

    @staticmethod
    def _merge_by_id(existing: list[object], additions: list[object]) -> list[object]:
        merged = {item.id: item for item in existing}
        for item in additions: merged.setdefault(item.id, item)
        return list(merged.values())
