"""End-to-end smoke test of Agents 1-4 on one sample RFP, auto-selecting the
top evidence per topic (standing in for the human-in-the-loop picks) so we
can verify the whole chain produces a grounded .docx."""

import sys

from pipeline.agent1_extract import extract_rfp
from pipeline.agent2_research import recommend_costing, research_topics
from pipeline.agent3_websearch import research_brand
from pipeline.agent4_draft import draft_proposal
from pipeline.docgen import generate_docx
from pipeline.schemas import EvidenceItem


def main(rfp_path: str, out_path: str):
    print("=== Agent 1: extract ===")
    extracted = extract_rfp(rfp_path)
    rfp = extracted["extraction"]
    print(f"client_name={rfp.client_name!r} scope_areas={rfp.scope_areas}")

    print("\n=== Agent 2: research ===")
    topics = rfp.scope_areas[:3] or [rfp.background[:80]]
    findings = research_topics(topics)
    all_evidence: list[EvidenceItem] = []
    for f in findings:
        print(f"topic={f.topic!r} evidence_count={len(f.evidence)} gap={f.gap_note!r}")
        all_evidence.extend(f.evidence)

    rfp_summary = f"{rfp.background}\nGoals: {rfp.goals}\nScope: {rfp.scope_areas}"
    costing = recommend_costing(rfp_summary)
    print(f"recommended costing: {costing.recommended_model}")

    print("\n=== Agent 3: web search ===")
    brand = research_brand(rfp.client_name or "the client", context=rfp.background[:200])
    print(f"brand summary: {brand.summary[:150]}...")

    print("\n=== Agent 4: draft ===")
    draft = draft_proposal(rfp, all_evidence, costing, brand)
    print(f"sections: {[s.section_id for s in draft.sections]}")

    print("\n=== docgen ===")
    path = generate_docx(draft, out_path, evidence_pool=all_evidence)
    print(f"wrote {path}")


if __name__ == "__main__":
    rfp_path = sys.argv[1] if len(sys.argv) > 1 else "/home/participant/build-with-skills/RFP_Dataset/TestingRFP/Request-for-Proposal-1.docx"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "/tmp/draft_proposal.docx"
    main(rfp_path, out_path)
