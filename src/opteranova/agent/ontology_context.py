from dataclasses import dataclass
from opteranova.ontology.models import OntologyDefinition

@dataclass(frozen=True)
class OntologyContext:
    ontology: OntologyDefinition

    @property
    def entity_types(self) -> frozenset[str]:
        return frozenset(item.id for item in self.ontology.entities)

    @property
    def relationship_types(self) -> frozenset[str]:
        return frozenset(item.id for item in self.ontology.relationships)

    def attributes_for(self, entity_type: str) -> dict[str, str]:
        entity = next((item for item in self.ontology.entities if item.id == entity_type), None)
        if entity is None: raise ValueError(f"Unknown entity type: {entity_type}")
        return {attribute.id: attribute.type.value for attribute in entity.attributes}

    def relationship_constraint(self, relationship_type: str) -> tuple[str, str]:
        relationship = next((item for item in self.ontology.relationships if item.id == relationship_type), None)
        if relationship is None: raise ValueError(f"Unknown relationship type: {relationship_type}")
        return relationship.source, relationship.target

    def prompt_schema(self) -> dict[str, object]:
        """Return a provider-neutral, serializable ontology summary."""
        return {
            "ontology_id": self.ontology.metadata.id,
            "ontology_version": self.ontology.metadata.version,
            "entity_types": sorted(self.entity_types),
            "relationships": [
                {"id": item.id, "source": item.source, "target": item.target}
                for item in self.ontology.relationships
            ],
        }
