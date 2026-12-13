from pathlib import Path

import yaml

from opteranova.ontology.models import (
    DomainDefinition,
    EntityDefinition,
    OntologyDefinition,
    OntologyMetadata,
    RelationshipDefinition,
)


def load_yaml(file_path: Path) -> dict:
    with file_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Invalid YAML structure: {file_path}")

    return data


def load_ontology(core_dir: Path) -> OntologyDefinition:
    metadata_data = load_yaml(core_dir / "metadata.yaml")
    domains_data = load_yaml(core_dir / "domains.yaml")
    entities_data = load_yaml(core_dir / "entities.yaml")
    relationships_data = load_yaml(core_dir / "relationships.yaml")

    return OntologyDefinition(
        metadata=OntologyMetadata.model_validate(
            metadata_data["ontology"]
        ),
        domains=[
            DomainDefinition.model_validate(item)
            for item in domains_data["domains"]
        ],
        entities=[
            EntityDefinition.model_validate(item)
            for item in entities_data["entities"]
        ],
        relationships=[
            RelationshipDefinition.model_validate(item)
            for item in relationships_data["relationships"]
        ],
    )
