from datetime import UTC, datetime

from opteranova.ingestion.models import SourceContent, SourceType
from opteranova.persistence.database import create_engine, create_session_factory
from opteranova.persistence.models import Base
from opteranova.persistence.repositories import PostgresEvidenceRepository, PostgresSourceContentRepository
from opteranova.ontology.models import Evidence


def test_sql_repositories_round_trip_with_postgres_compatible_schema():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    sessions = create_session_factory(engine)
    sources = PostgresSourceContentRepository(sessions)
    evidence = PostgresEvidenceRepository(sessions)
    source = SourceContent(id="source_1", assessment_id="assessment_1", source_type=SourceType.DOCUMENT,
        source_reference="document:brief.txt", content="A passage", retrieved_at=datetime.now(UTC))
    item = Evidence(id="evidence_1", source_id=source.id, source_type="document",
        source_reference=source.source_reference, content="A passage", retrieved_at=datetime.now(UTC))

    sources.save(source)
    evidence.save_for_assessment(source.assessment_id, item)

    assert sources.get_by_id(source.id) == source
    assert evidence.get_by_assessment_id(source.assessment_id) == [item]
