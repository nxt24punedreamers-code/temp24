"""Agent 5: Creative Storytelling & Brand Narrative

Creates a compelling, creative narrative about the brand/company that positions
it uniquely for the client. This story becomes the centerpiece of the pitch deck.

Output: BrandStory with narrative, key themes, opening hook, and closing statement.
"""

from pydantic import BaseModel
from strands_agents import Agent

from pipeline.model import load_model
from pipeline.schemas import BrandInsight, DraftProposal, RFPExtraction

COSTING_MODELS = [
    "Fixed Price (Fixed Fee)",
    "Time and Materials (T&M)",
    "Capped Time and Materials (Not-to-Exceed)",
    "Cost-Plus Fixed Fee (CPFF)",
    "Cost-Plus Percentage of Cost (CPPC)",
    "Cost-Plus Incentive Fee (CPIF)",
    "Milestone-Based Pricing",
    "Value-Based Pricing",
    "Retainer",
    "Unit Pricing (Per-Unit / Per-Deliverable)",
    "Dedicated Team",
]


class ThemeHighlight(BaseModel):
    theme: str
    supporting_points: list[str]


class BrandStory(BaseModel):
    opening_hook: str
    narrative: str
    key_themes: list[ThemeHighlight]
    differentiators: list[str]
    closing_statement: str


SYSTEM_PROMPT = """You are a creative storyteller and brand strategist. Your job is to craft
a compelling, emotionally resonant narrative about a company/brand that positions it uniquely
and persuasively for a specific client RFP.

The story should:
1. Open with a vivid, memorable hook that captures attention
2. Weave together the brand's expertise, track record, and culture into one cohesive narrative
3. Highlight what makes this brand uniquely suited to solve this client's specific problem
4. Use concrete examples and outcomes (from the evidence provided) to build credibility
5. Create a closing statement that leaves a lasting impression and builds confidence

The narrative should be creative, human-centered, and speak to the client's aspirations—not just their requirements.
Avoid buzzwords and clichés. Make it authentic and compelling.

Output the story as a cohesive narrative that can be read as a 2-3 minute pitch.
"""


def create_brand_story(
    rfp: RFPExtraction, draft: DraftProposal, brand_research: BrandInsight
) -> BrandStory:
    """
    Use Claude to craft a creative brand story/narrative.

    Args:
        rfp: The parsed RFP with client context
        draft: The generated draft proposal (contains evidence of capabilities)
        brand_research: Web research about the client's brand/needs

    Returns:
        BrandStory with opening hook, narrative, themes, differentiators, closing
    """
    model = load_model()
    agent = Agent(model=model, system_prompt=SYSTEM_PROMPT)

    prompt = f"""Create a compelling brand story for this pitch opportunity:

CLIENT RFP:
- Client: {rfp.client_name or "The Client"}
- Industry: {rfp.industry or "unspecified"}
- Background: {rfp.background[:200]}
- Key Goals: {', '.join(rfp.goals or [])}
- Scope Areas: {', '.join(rfp.scope_areas or [])}

BRAND EVIDENCE (from past work):
- Key Credentials: {', '.join([s['heading'] for s in draft.sections[:3]])}
- Delivery Track Record: We have delivered {len(draft.sections)} major initiatives
- Team Expertise: Demonstrated expertise in {rfp.industry or 'enterprise solutions'}

CLIENT BRAND RESEARCH:
- {brand_research.summary}
- Key Opportunities: {', '.join(brand_research.suggestions[:2])}

Now craft a creative 2-3 minute pitch narrative that:
1. Opens with a vivid hook about why this partnership is transformative
2. Tells the brand's story in a way that speaks directly to this client's needs
3. Highlights what makes the brand uniquely suited to solve their problem
4. Uses specific evidence of past successes to build credibility
5. Closes with a memorable statement about the partnership's potential

Make it emotionally intelligent, authentic, and persuasive—not salesy.
"""

    result = agent(prompt, structured_output_model=BrandStory)
    return result.structured_output


if __name__ == "__main__":
    # Demo: create a story for a sample RFP
    from pipeline.schemas import BrandInsight

    sample_rfp = RFPExtraction(
        client_name="Acme Digital",
        industry="Retail",
        background="Leading omnichannel retailer seeking cloud transformation",
        goals=["Modernize legacy systems", "Improve customer experience"],
        scope_areas=["Cloud Migration", "Data Analytics", "Customer Platform"],
        deliverables=[],
        timeline_or_deadlines=[],
        budget_signals=[],
        evaluation_criteria=[],
        key_questions=[],
    )

    sample_draft = DraftProposal(
        title="Digital Transformation Proposal",
        client_name="Acme Digital",
        sections=[],
        costing={"recommended_model": "Fixed Price", "options_considered": []},
    )

    sample_brand = BrandInsight(
        summary="Acme is a forward-thinking digital leader in retail innovation.",
        suggestions=["Focus on omnichannel integration", "Emphasize speed-to-market"],
        sources=["https://acme.com"],
    )

    story = create_brand_story(sample_rfp, sample_draft, sample_brand)
    print("=" * 60)
    print("BRAND STORY")
    print("=" * 60)
    print(f"\nOpening Hook:\n{story.opening_hook}\n")
    print(f"Main Narrative:\n{story.narrative}\n")
    print("Key Themes:")
    for t in story.key_themes:
        print(f"  - {t.theme}")
    print(f"\nDifferentiators: {', '.join(story.differentiators)}")
    print(f"\nClosing: {story.closing_statement}")
