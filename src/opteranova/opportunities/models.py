from enum import Enum

from pydantic import Field

from opteranova.ontology.models import StrictModel


class OpportunityPriority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class OpportunityStatus(str, Enum):
    CANDIDATE = "candidate"
    REVIEWED = "reviewed"
    ACCEPTED = "accepted"
    DISMISSED = "dismissed"


class Opportunity(StrictModel):
    id: str
    title: str
    description: str
    rationale: str
    source_gap_id: str | None = None
    priority: OpportunityPriority = OpportunityPriority.MEDIUM
    status: OpportunityStatus = OpportunityStatus.CANDIDATE
    possible_approaches: list[str] = Field(default_factory=list)
    validation_questions: list[str] = Field(default_factory=list)
    suggested_next_step: str = "Discuss and validate this candidate with the business owner."
    evaluation_criteria: list[str] = Field(default_factory=lambda: [
        "Expected business impact",
        "Implementation feasibility",
        "Required effort and investment",
        "Risks and dependencies",
    ])


class TransformationProposal(StrictModel):
    id: str
    opportunity_id: str
    title: str
    business_objective: str
    expected_outcome: str
    required_capabilities: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    kpis: list[str] = Field(default_factory=list)
    implementation_steps: list[str] = Field(default_factory=list)
    first_step: str
    status: str = "draft_for_review"


def proposal_from_opportunity(opportunity: Opportunity) -> TransformationProposal:
    return TransformationProposal(
        id=f"proposal_{opportunity.id}",
        opportunity_id=opportunity.id,
        title=f"Proposal: {opportunity.title.removeprefix('Investigate: ')}",
        business_objective=opportunity.description,
        expected_outcome="A validated current-state understanding and an agreed improvement direction.",
        required_capabilities=["Business owner participation", "Current-state process information", "Evidence-based review"],
        dependencies=["Opportunity confirmed by the business", "Relevant process and system information available"],
        kpis=["Baseline measure agreed with the business owner", "Target outcome defined and measurable"],
        implementation_steps=["Validate the current state", "Define the target state", "Pilot the selected improvement", "Review results and decide next steps"],
        first_step=opportunity.suggested_next_step,
    )


def opportunities_from_gaps(gaps: list) -> list[Opportunity]:
    """Create reviewable MVP candidates from open knowledge gaps.

    These are discovery prompts, not automated recommendations or ROI claims.
    """
    result = []
    for gap in gaps:
        # Deferred gaps remain candidates for later review; resolved gaps do not.
        if getattr(gap, "status", None).value == "resolved":
            continue
        priority = OpportunityPriority(gap.priority.value)
        result.append(Opportunity(
            id=f"opportunity_{gap.id}",
            title=f"Investigate: {gap.question}",
            description="Validate this area with the business before selecting a solution.",
            rationale=gap.reason or "The assessment identified insufficient information in this area.",
            source_gap_id=gap.id,
            priority=priority,
            possible_approaches=["Process improvement", "Information or system improvement", "Automation or AI (only if justified)"],
            validation_questions=[
                "Does this issue occur in the organization today?",
                "Who is affected and what business outcome is impacted?",
                "What evidence or internal data would confirm the opportunity?",
            ],
            suggested_next_step="Interview the responsible business owner and collect current-state evidence.",
        ))
    return result
