from opteranova.persistence.factory import create_postgres_repositories


def test_postgres_repository_factory_builds_all_repositories():
    repositories = create_postgres_repositories("sqlite+pysqlite:///:memory:")
    assert repositories.assessments is not None
    assert repositories.sources is not None
    assert repositories.graphs is not None
    assert repositories.evidence is not None
    assert repositories.assertions is not None
    assert repositories.knowledge_gaps is not None
