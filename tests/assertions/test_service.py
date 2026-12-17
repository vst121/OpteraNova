from datetime import UTC, datetime
import pytest

from opteranova.assertions import AssertionService, InMemoryAssertionRepository
from opteranova.ontology.models import Assertion, AssertionObject, EpistemicStatus, PredicateType


def make_assertion(ontology, assertion_id="assertion_1"):
    entity = next(x for x in ontology.entities if x.attributes)
    attribute = entity.attributes[0]
    value = "value" if attribute.type.value == "string" else 1
    now = datetime.now(UTC)
    return Assertion(id=assertion_id, subject_id="entity_1", subject_type=entity.id,
        predicate=attribute.id, predicate_type=PredicateType.ATTRIBUTE,
        object=AssertionObject(type=attribute.type.value, value=value),
        epistemic_status=EpistemicStatus.CONFIRMED, evidence_ids=["evidence_1"],
        created_at=now, updated_at=now)


def test_assertion_is_validated_and_isolated_by_assessment(ontology):
    service = AssertionService(ontology, InMemoryAssertionRepository())
    assertion = make_assertion(ontology)
    service.save("a1", assertion)

    assert service.get_by_id(assertion.id) == assertion
    assert service.get_by_assessment_id("a1") == [assertion]
    assert service.get_by_assessment_id("a2") == []


def test_invalid_assertion_is_rejected(ontology):
    service = AssertionService(ontology, InMemoryAssertionRepository())
    invalid = make_assertion(ontology).model_copy(update={"predicate": "unknown"})
    with pytest.raises(ValueError, match="unknown attribute"):
        service.save("a1", invalid)
