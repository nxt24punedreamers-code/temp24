"""Agent 4: assembles the draft proposal from the RFP extraction + selected
evidence + costing choice + brand insight, grounded strictly in evidence the
human has approved. Also handles section-level re-edits and renders the
final Word document.

Human-in-the-loop happens one level up (server.py / the Streamlit UI): this
module exposes `draft_proposal()` to run once the user has picked which
evidence items and costing model to use, and `edit_section()` to revise one
section on request - it never invents new evidence beyond what's passed in.
"""

import json

from strands import Agent

from model.load import load_model
from pipeline.schemas import BrandInsight, CostingRecommendation, DraftProposal, DraftSection, EvidenceItem, RFPExtraction

SYSTEM_PROMPT = """\
You are a proposal writer. Draft a pitch proposal using ONLY the evidence \
items you are given - each claim about past work, expertise, or results \
must cite its source as "doc_id:heading" in that section's `citations`. \
Never invent a case study, credential, result, or capability that is not in \
the evidence provided. If a section of the RFP has no supporting evidence, \
write the section honestly noting the gap and add a matching entry to \
`gap_flags` - do not pad with invented claims. Keep each section focused and \
client-facing (this is a pitch document, not an internal brief).
"""

EDIT_SYSTEM_PROMPT = """\
You are revising one section of a pitch proposal per the reviewer's \
instruction. You may re-draw on the evidence pool provided, but you may NOT \
introduce any claim that isn't backed by that evidence pool. Keep citations \
accurate - update `citations` to match whatever evidence the revised text \
actually uses. If the instruction asks for something the evidence can't \
support, follow the instruction as far as the evidence allows and add a \
gap_flag explaining what's missing.
"""


def _evidence_block(evidence: list[EvidenceItem]) -> str:
    return "\n\n".join(
        f"[{e.doc_id}:{e.heading}] (type={e.doc_type}, client={e.client})\n{e.text}" for e in evidence
    )


def draft_proposal(
    rfp: RFPExtraction,
    selected_evidence: list[EvidenceItem],
    costing: CostingRecommendation,
    brand: BrandInsight | None = None,
) -> DraftProposal:
    agent = Agent(model=load_model(), system_prompt=SYSTEM_PROMPT)

    brand_block = ""
    if brand and (brand.summary or brand.suggestions):
        brand_block = (
            "\nBrand research (cite URLs in sources list if used for tone/visual suggestions):\n"
            f"Summary: {brand.summary}\nSuggestions: {brand.suggestions}\nSources: {brand.sources}\n"
        )

    prompt = f"""\
Draft a pitch proposal responding to this RFP.

RFP extraction:
{rfp.model_dump_json(indent=2)}

Approved evidence pool (cite as doc_id:heading):
{_evidence_block(selected_evidence)}

Costing recommendation already decided by the reviewer - include it as its \
own section titled "Commercial Approach", stating the model and rationale:
{costing.model_dump_json(indent=2)}
{brand_block}

Produce one section per RFP scope area plus an Executive Summary section \
first and the Commercial Approach section. Use section_id values like \
"exec_summary", "scope_1", "scope_2", ..., "commercial_approach".
"""
    result = agent(prompt, structured_output_model=DraftProposal)
    return result.structured_output


def edit_section(
    draft: DraftProposal,
    section_id: str,
    instruction: str,
    evidence_pool: list[EvidenceItem],
) -> DraftSection:
    target = next((s for s in draft.sections if s.section_id == section_id), None)
    if target is None:
        raise ValueError(f"no section with id {section_id!r}")

    agent = Agent(model=load_model(), system_prompt=EDIT_SYSTEM_PROMPT)
    prompt = f"""\
Current section:
{target.model_dump_json(indent=2)}

Reviewer instruction:
{instruction}

Evidence pool available for this revision (cite as doc_id:heading):
{_evidence_block(evidence_pool)}

Return the revised section with the same section_id ({section_id!r}).
"""
    result = agent(prompt, structured_output_model=DraftSection)
    revised = result.structured_output
    revised.section_id = section_id
    return revised


def apply_section_edit(draft: DraftProposal, revised: DraftSection) -> DraftProposal:
    draft.sections = [revised if s.section_id == revised.section_id else s for s in draft.sections]
    return draft


if __name__ == "__main__":
    print(json.dumps({"module": "agent4_draft", "entrypoints": ["draft_proposal", "edit_section"]}))
