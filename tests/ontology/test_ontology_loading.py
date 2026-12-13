from pathlib import Path

from opteranova.ontology.loader import load_ontology
from opteranova.ontology.validator import validate_ontology


def test_load_and_validate_ontology():
    project_root = Path(__file__).resolve().parents[2]
    core_dir = project_root / "ontology" / "core"

    ontology = load_ontology(core_dir)

    validate_ontology(ontology)

    assert ontology.metadata.id == "opteranova.business"
    assert len(ontology.entities) == 19
    assert len(ontology.domains) == 6
