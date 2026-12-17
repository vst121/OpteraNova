from dataclasses import dataclass

from .database import create_engine, create_session_factory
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

def create_postgres_repositories(database_url: str) -> PostgresRepositories:
    """Build all application repositories over one SQLAlchemy session factory."""
    sessions = create_session_factory(create_engine(database_url))
    return PostgresRepositories(
        assessments=PostgresAssessmentRepository(sessions),
        sources=PostgresSourceContentRepository(sessions),
        graphs=PostgresKnowledgeGraphRepository(sessions),
        evidence=PostgresEvidenceRepository(sessions),
        assertions=PostgresAssertionRepository(sessions),
        knowledge_gaps=PostgresKnowledgeGapRepository(sessions),
    )
