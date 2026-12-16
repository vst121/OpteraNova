
import pytest
from pydantic import ValidationError
from datetime import datetime, timezone

from opteranova.ontology.models import (
    Assertion,
    AssertionEvidenceLink,
    AssertionObject,
    EpistemicStatus,
    Evidence,
    EvidenceRelationType,
    KnowledgeGap,
    KnowledgeGapPriority,
    KnowledgeGapStatus,
    AttributeDefinition,
    AttributeType,
    Cardinality,
    DomainDefinition,
    EntityDefinition,
    PredicateType,
    RelationshipDefinition,
)


def test_valid_domain_definition():
    domain = DomainDefinition(
        id="organization",
        name="Organization",
        description="Organizational concepts.",
    )

    assert domain.id == "organization"


def test_valid_entity_definition():
    entity = EntityDefinition(
        id="organization",
        name="Organization",
        domain="organization",
        description="A legal or operational organization.",
        attributes=[
            AttributeDefinition(
                id="name",
                type=AttributeType.STRING,
                required=True,
            )
        ],
    )

    assert entity.attributes[0].id == "name"
    assert entity.attributes[0].required is True


def test_valid_relationship_definition():
    relationship = RelationshipDefinition(
        id="has_unit",
        name="Has Unit",
        domain="organization",
        source="organization",
        target="business_unit",
        cardinality=Cardinality.ONE_TO_MANY,
        description="An organization contains business units.",
    )

    assert relationship.source == "organization"
    assert relationship.target == "business_unit"


def test_entity_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        EntityDefinition(
            id="organization",
            name="Organization",
            domain="organization",
            description="Test organization.",
            unexpected_field="not allowed",
        )


def test_invalid_attribute_type_is_rejected():
    with pytest.raises(ValidationError):
        AttributeDefinition(
            id="name",
            type="unsupported",
        )



def test_assertion_rejects_invalid_confidence():
    now = datetime.now(timezone.utc)

    with pytest.raises(ValidationError):
        Assertion(
            id="assertion_001",
            subject_id="company_001",
            predicate="headquartered_in",
            object=AssertionObject(
                type="location",
                value="Mannheim",
            ),
            epistemic_status=EpistemicStatus.CONFIRMED,
            confidence=1.5,
            created_at=now,
            updated_at=now,
        )

def test_valid_assertion():
    now = datetime.now(timezone.utc)

    assertion = Assertion(
        id="assertion_001",
        subject_id="company_001",
        subject_type="organization",
        predicate="has_unit",
        predicate_type=PredicateType.RELATIONSHIP,
        object=AssertionObject(
            type="business_unit",
            value="business_unit_001",
        ),
        epistemic_status=EpistemicStatus.CONFIRMED,
        confidence=0.99,
        evidence_ids=["evidence_001"],
        created_at=now,
        updated_at=now,
    )

    assert assertion.subject_id == "company_001"
    assert assertion.subject_type == "organization"
    assert assertion.object.value == "business_unit_001"
    assert assertion.confidence == 0.99


def test_assertion_rejects_invalid_validity_period():
    now = datetime.now(timezone.utc)

    with pytest.raises(
        ValidationError,
        match="valid_until cannot be earlier",
    ):
        Assertion(
            id="assertion_001",
            subject_id="company_001",
            subject_type="organization",
            predicate="has_unit",
            predicate_type=PredicateType.RELATIONSHIP,
            object=AssertionObject(
                type="business_unit",
                value="business_unit_001",
            ),
            epistemic_status=EpistemicStatus.CONFIRMED,
            valid_from=datetime(
                2026, 12, 16, tzinfo=timezone.utc
            ),
            valid_until=datetime(
                2026, 1, 1, tzinfo=timezone.utc
            ),
            created_at=now,
            updated_at=now,
        )

def test_valid_evidence():
    evidence = Evidence(
        id="evidence_001",
        source_id="source_website_001",
        source_type="website",
        source_reference="https://example.com/company",
        location="Company overview",
        content="The company is based in Mannheim.",
        retrieved_at=datetime.now(timezone.utc),
    )

    assert evidence.source_type == "website"
    assert evidence.content


def test_evidence_rejects_empty_content():
    with pytest.raises(ValidationError):
        Evidence(
            id="evidence_001",
            source_id="source_website_001",
            source_type="website",
            source_reference="https://example.com",
            content="",
            retrieved_at=datetime.now(timezone.utc),
        )


def test_valid_assertion_evidence_link():
    link = AssertionEvidenceLink(
        assertion_id="assertion_001",
        evidence_id="evidence_001",
        relation=EvidenceRelationType.SUPPORTS,
    )

    assert link.relation == EvidenceRelationType.SUPPORTS


def test_valid_knowledge_gap():
    now = datetime.now(timezone.utc)

    gap = KnowledgeGap(
        id="gap_001",
        subject_id="company_001",
        question="Which ERP system does the company use?",
        reason="Required for assessing process automation opportunities.",
        priority=KnowledgeGapPriority.HIGH,
        status=KnowledgeGapStatus.OPEN,
        created_at=now,
        updated_at=now,
    )

    assert gap.priority == KnowledgeGapPriority.HIGH
    assert gap.status == KnowledgeGapStatus.OPEN


def test_knowledge_gap_defaults():
    now = datetime.now(timezone.utc)

    gap = KnowledgeGap(
        id="gap_002",
        question="What systems support the production process?",
        created_at=now,
        updated_at=now,
    )

    assert gap.priority == KnowledgeGapPriority.MEDIUM
    assert gap.status == KnowledgeGapStatus.OPEN
