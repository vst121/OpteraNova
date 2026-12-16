
from pathlib import Path

import pytest

from opteranova.ontology.loader import load_ontology


@pytest.fixture
def ontology():
    project_root = Path(__file__).resolve().parents[1]
    core_dir = project_root / "ontology" / "core"

    return load_ontology(core_dir)
