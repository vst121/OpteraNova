from datetime import UTC, datetime
import socket

import pytest

from opteranova.assessments.service import AssessmentService
from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.persistence import create_postgres_repositories


def _postgres_available() -> bool:
    try:
        with socket.create_connection(("127.0.0.1", 5439), timeout=0.5):
            return True
    except OSError:
        return False


@pytest.mark.skipif(not _postgres_available(), reason="PostgreSQL Docker service is not running")
def test_postgres_assessment_and_source_round_trip():
    repositories = create_postgres_repositories(
        "postgresql+psycopg://opteranova:opteranova_dev@localhost:5439/opteranova"
    )
    service = AssessmentService(repositories.assessments)
    # Use a minimal ontology-like object only for the service's metadata access.
    class Metadata:
        id = "opteranova.business"
        version = "0.1.0"
    class Ontology:
        metadata = Metadata()

    assessment = service.create("org_integration", Ontology())
    source = SourceContent(
        id="source_integration",
        assessment_id=assessment.id,
        source_type=SourceType.COMPANY_PROFILE,
        source_reference="company-profile:integration",
        content="Integration test source",
        retrieved_at=datetime.now(UTC),
    )
    repositories.sources.save(source)

    assert repositories.assessments.get_by_id(assessment.id) == assessment
    assert repositories.sources.get_by_id(source.id) == source

    repositories.assessments.delete(assessment.id)
