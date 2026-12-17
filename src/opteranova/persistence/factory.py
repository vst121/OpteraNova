from dataclasses import dataclass

from .database import PostgresUnitOfWork, UnitOfWorkSessionFactory, create_engine, create_session_factory
from .repositories import (
    PostgresAssertionRepository,
    PostgresAssessmentRepository,
    PostgresEvidenceRepository,
    PostgresKnowledgeGapRepository,
    PostgresKnowledgeGraphRepository,
    PostgresSourceContentRepository,
)

@dataclass(frozen=True)
class PostgresRepositories:
    assessments: PostgresAssessmentRepository
    sources: PostgresSourceContentRepository
    graphs: PostgresKnowledgeGraphRepository
    evidence: PostgresEvidenceRepository
    assertions: PostgresAssertionRepository
    knowledge_gaps: PostgresKnowledgeGapRepository
    unit_of_work: PostgresUnitOfWork

def create_postgres_repositories(database_url: str) -> PostgresRepositories:
    """Build all application repositories over one SQLAlchemy session factory."""
    sessions = create_session_factory(create_engine(database_url))
    unit_of_work = PostgresUnitOfWork(sessions)
    shared_sessions = UnitOfWorkSessionFactory(sessions, unit_of_work)
    return PostgresRepositories(
        assessments=PostgresAssessmentRepository(shared_sessions),
        sources=PostgresSourceContentRepository(shared_sessions),
        graphs=PostgresKnowledgeGraphRepository(shared_sessions),
        evidence=PostgresEvidenceRepository(shared_sessions),
        assertions=PostgresAssertionRepository(shared_sessions),
        knowledge_gaps=PostgresKnowledgeGapRepository(shared_sessions),
        unit_of_work=unit_of_work,
    )
