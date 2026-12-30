from datetime import UTC, datetime

from opteranova.ontology.models import KnowledgeGap
from opteranova.opportunities.models import opportunities_from_gaps, proposal_from_opportunity


def test_open_knowledge_gap_becomes_reviewable_opportunity() -> None:
    gap = KnowledgeGap(
        id="gap_1",
        question="How are orders approved?",
        reason="The public source does not describe the workflow.",
        priority="high",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    opportunities = opportunities_from_gaps([gap])

    assert len(opportunities) == 1
    assert opportunities[0].priority.value == "high"
    assert opportunities[0].source_gap_id == "gap_1"
    assert "AI" in opportunities[0].possible_approaches[-1]
    assert opportunities[0].validation_questions
    assert "business owner" in opportunities[0].suggested_next_step
    assert "Expected business impact" in opportunities[0].evaluation_criteria

    proposal = proposal_from_opportunity(opportunities[0])
    assert proposal.opportunity_id == opportunities[0].id
    assert proposal.status == "draft_for_review"
    assert proposal.first_step == opportunities[0].suggested_next_step
    assert proposal.kpis
    assert len(proposal.implementation_steps) == 4


def test_resolved_knowledge_gap_does_not_create_opportunity() -> None:
    gap = KnowledgeGap(
        id="gap_resolved",
        question="Which system handles orders?",
        status="resolved",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    assert opportunities_from_gaps([gap]) == []
