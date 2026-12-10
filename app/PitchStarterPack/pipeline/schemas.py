"""Shared structured-output schemas passed between pipeline stages."""

from pydantic import BaseModel, Field


class RFPEvaluationCriterion(BaseModel):
    criterion: str
    weight_or_notes: str = ""


class RFPExtraction(BaseModel):
    client_name: str = ""
    industry: str = ""
    background: str = Field(default="", description="Context/ambition the client described")
    goals: list[str] = Field(default_factory=list)
    scope_areas: list[str] = Field(default_factory=list, description="Named workstreams / sections of the RFP")
    deliverables: list[str] = Field(default_factory=list)
    evaluation_criteria: list[RFPEvaluationCriterion] = Field(default_factory=list)
    timeline_or_deadlines: list[str] = Field(default_factory=list)
    budget_signals: list[str] = Field(default_factory=list, description="Any pricing/budget hints in the RFP text")
    key_questions: list[str] = Field(
        default_factory=list, description="Specific questions the respondent must answer"
    )


class EvidenceItem(BaseModel):
    doc_id: str
    doc_type: str
    heading: str
    source_path: str
    client: str | None = None
    text: str
    relevance_note: str = ""


class ResearchFindings(BaseModel):
    topic: str
    evidence: list[EvidenceItem] = Field(default_factory=list)
    gap_note: str = Field(default="", description="Set when no suitable evidence was found for this topic")


class CostingOption(BaseModel):
    model: str
    rationale: str
    fit_score: int = Field(ge=1, le=5)


class CostingRecommendation(BaseModel):
    options_considered: list[CostingOption] = Field(default_factory=list)
    recommended_model: str
    recommendation_rationale: str
    precedent_proposals: list[str] = Field(default_factory=list, description="doc_ids of similar past proposals")


class BrandInsight(BaseModel):
    summary: str
    suggestions: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list, description="URLs")


class DraftSection(BaseModel):
    section_id: str
    heading: str
    content: str
    citations: list[str] = Field(default_factory=list, description="doc_id:heading references")
    gap_flags: list[str] = Field(default_factory=list)


class DraftProposal(BaseModel):
    title: str
    client_name: str
    sections: list[DraftSection] = Field(default_factory=list)
    costing: CostingRecommendation | None = None
