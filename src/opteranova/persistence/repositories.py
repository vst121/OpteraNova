from sqlalchemy import delete, select
from sqlalchemy.orm import sessionmaker

from opteranova.assertions.repositories.base import AssertionRepository
from opteranova.assessments.repositories.base import AssessmentRepository
from opteranova.evidence.repositories.base import EvidenceRepository
from opteranova.ingestion.repositories.base import SourceContentRepository
from opteranova.knowledge_gaps.repositories.base import KnowledgeGapRepository
from opteranova.knowledge_graph.repositories.base import KnowledgeGraphRepository
from opteranova.ontology.models import Assertion, Evidence, KnowledgeGap
from opteranova.ingestion.models import SourceContent
from opteranova.knowledge_graph.models import AssessmentStatus, CompanyAssessment, CompanyKnowledgeGraph
from .models import JsonRecord, SourceRecord

class _JsonRepository:
    record_type: str
    model: type
    def __init__(self, session_factory: sessionmaker): self._sessions = session_factory
    def _get(self, record_id: str):
        with self._sessions() as session:
            row = session.get(JsonRecord, (self.record_type, record_id))
            return self.model.model_validate(row.payload) if row else None
    def _list(self, assessment_id: str):
        with self._sessions() as session:
            rows = session.scalars(select(JsonRecord).where(JsonRecord.record_type == self.record_type, JsonRecord.assessment_id == assessment_id)).all()
            return [self.model.model_validate(row.payload) for row in rows]
    def _save(self, record, assessment_id: str | None):
        with self._sessions.begin() as session:
            row = session.get(JsonRecord, (self.record_type, record.id))
            if row is None:
                session.add(JsonRecord(record_type=self.record_type, record_id=record.id, assessment_id=assessment_id, payload=record.model_dump(mode="json")))
            else:
                row.assessment_id, row.payload = assessment_id, record.model_dump(mode="json")
    def _delete(self, record_id: str):
        with self._sessions.begin() as session: session.execute(delete(JsonRecord).where(JsonRecord.record_type == self.record_type, JsonRecord.record_id == record_id))

class PostgresAssessmentRepository(_JsonRepository, AssessmentRepository):
    record_type, model = "assessment", CompanyAssessment
    def save(self, assessment): self._save(assessment, assessment.id)
    def list_all(self, status: AssessmentStatus | None = None):
        with self._sessions() as session:
            statement = select(JsonRecord).where(JsonRecord.record_type == self.record_type)
            rows = session.scalars(statement).all()
            assessments = [self.model.model_validate(row.payload) for row in rows]
            return [item for item in assessments if status is None or item.status == status]
    def get_by_id(self, assessment_id): return self._get(assessment_id)
    def delete(self, assessment_id): self._delete(assessment_id)

class PostgresSourceContentRepository(SourceContentRepository):
    def __init__(self, session_factory): self._sessions = session_factory
    def save(self, source):
        with self._sessions.begin() as session:
            row = session.get(SourceRecord, source.id)
            if row is None: session.add(SourceRecord(id=source.id, assessment_id=source.assessment_id, payload=source.model_dump(mode="json")))
            else: row.assessment_id, row.payload = source.assessment_id, source.model_dump(mode="json")
    def get_by_id(self, source_id):
        with self._sessions() as session:
            row = session.get(SourceRecord, source_id)
            return SourceContent.model_validate(row.payload) if row else None
    def get_by_assessment_id(self, assessment_id):
        with self._sessions() as session:
            rows = session.scalars(select(SourceRecord).where(SourceRecord.assessment_id == assessment_id)).all()
            return [SourceContent.model_validate(row.payload) for row in rows]

class PostgresEvidenceRepository(_JsonRepository, EvidenceRepository):
    record_type, model = "evidence", Evidence
    def save(self, evidence): self._save(evidence, None)
    def save_for_assessment(self, assessment_id, evidence): self._save(evidence, assessment_id)
    def get_by_id(self, evidence_id): return self._get(evidence_id)
    def get_by_assessment_id(self, assessment_id): return self._list(assessment_id)

class PostgresAssertionRepository(_JsonRepository, AssertionRepository):
    record_type, model = "assertion", Assertion
    def save(self, assessment_id, assertion): self._save(assertion, assessment_id)
    def get_by_id(self, assertion_id): return self._get(assertion_id)
    def get_by_assessment_id(self, assessment_id): return self._list(assessment_id)

class PostgresKnowledgeGapRepository(_JsonRepository, KnowledgeGapRepository):
    record_type, model = "knowledge_gap", KnowledgeGap
    def save(self, assessment_id, gap): self._save(gap, assessment_id)
    def get_by_id(self, gap_id): return self._get(gap_id)
    def get_by_assessment_id(self, assessment_id): return self._list(assessment_id)

class PostgresKnowledgeGraphRepository(_JsonRepository, KnowledgeGraphRepository):
    record_type, model = "graph", CompanyKnowledgeGraph
    def save(self, graph): self._save(graph, graph.assessment_id)
    def get_by_id(self, graph_id): return self._get(graph_id)
    def get_by_assessment_id(self, assessment_id):
        graphs = self._list(assessment_id)
        return graphs[0] if graphs else None
