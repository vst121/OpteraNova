from .models import ExtractionOutput
from .ontology_context import OntologyContext

class ExtractionOutputValidator:
    def validate(self, output: ExtractionOutput, ontology_context: OntologyContext) -> None:
        errors: list[str] = []
        if (output.entities or output.relationships or output.assertions) and not output.evidence:
            errors.append("Meaningful extraction output requires at least one evidence record.")
        entity_types = {item.id: item.canonical_type for item in output.entities}
        relationship_definitions = {item.id: item for item in ontology_context.ontology.relationships}
        for relationship in output.relationships:
            definition = relationship_definitions.get(relationship.canonical_type)
            if definition is None:
                errors.append(f"Relationship '{relationship.id}' uses unknown type '{relationship.canonical_type}'.")
                continue
            source_type = entity_types.get(relationship.source_entity_id)
            target_type = entity_types.get(relationship.target_entity_id)
            if source_type is None or target_type is None:
                errors.append(f"Relationship '{relationship.id}' references a missing candidate endpoint.")
                continue
            if source_type != definition.source or target_type != definition.target:
                errors.append(f"Relationship '{relationship.id}' expects {definition.source}->{definition.target}, received {source_type}->{target_type}.")
        for name, items in (("entity", output.entities), ("relationship", output.relationships), ("evidence", output.evidence), ("assertion", output.assertions), ("knowledge gap", output.knowledge_gaps)):
            ids = [item.id for item in items]
            if len(ids) != len(set(ids)):
                errors.append(f"Duplicate {name} IDs in model output.")
        evidence_ids = {item.id for item in output.evidence}
        for assertion in output.assertions:
            missing = set(assertion.evidence_ids) - evidence_ids
            if missing:
                errors.append(f"Assertion '{assertion.id}' references missing evidence: {sorted(missing)}")
        if errors:
            raise ValueError("Invalid extraction output:\n- " + "\n- ".join(errors))
