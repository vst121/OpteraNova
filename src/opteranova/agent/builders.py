from datetime import UTC, datetime
from hashlib import sha256
from uuid import uuid4

from opteranova.agent.source_context import SourceChunk
from opteranova.ontology.models import Assertion, AssertionObject, Evidence, EpistemicStatus, PredicateType

class EvidenceBuilder:
    @staticmethod
    def from_chunk(chunk: SourceChunk, evidence_id: str | None = None) -> Evidence:
        return Evidence(
            id=evidence_id or f"evidence_{uuid4().hex}",
            source_id=chunk.source_id,
            source_type=chunk.source_type.value,
            source_reference=chunk.source_reference,
            location=chunk.location,
            content=chunk.content,
            retrieved_at=chunk.retrieved_at,
            content_hash=sha256(chunk.content.encode("utf-8")).hexdigest(),
        )

class AssertionBuilder:
    @staticmethod
    def build(*, subject_id: str, subject_type: str, predicate: str, predicate_type: PredicateType,
              object_type: str, object_value: object, evidence_ids: list[str],
              epistemic_status: EpistemicStatus, confidence: float | None = None,
              assertion_id: str | None = None) -> Assertion:
        now = datetime.now(UTC)
        return Assertion(
            id=assertion_id or f"assertion_{uuid4().hex}", subject_id=subject_id,
            subject_type=subject_type, predicate=predicate, predicate_type=predicate_type,
            object=AssertionObject(type=object_type, value=object_value),
            epistemic_status=epistemic_status, confidence=confidence,
            evidence_ids=list(dict.fromkeys(evidence_ids)), created_at=now, updated_at=now,
        )
