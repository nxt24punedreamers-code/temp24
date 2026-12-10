"""Renders a DraftProposal into a .docx file, with an evidence/citations
appendix so every claim's source is checkable."""

from docx import Document
from docx.shared import Pt

from pipeline.schemas import DraftProposal, EvidenceItem


def generate_docx(draft: DraftProposal, out_path: str, evidence_pool: list[EvidenceItem] | None = None) -> str:
    doc = Document()

    doc.add_heading(draft.title or "Pitch Proposal", level=0)
    if draft.client_name:
        doc.add_paragraph(f"Prepared for: {draft.client_name}")

    evidence_by_key = {f"{e.doc_id}:{e.heading}": e for e in (evidence_pool or [])}

    for section in draft.sections:
        doc.add_heading(section.heading, level=1)
        doc.add_paragraph(section.content)

        if section.citations:
            p = doc.add_paragraph()
            run = p.add_run("Sources: ")
            run.bold = True
            run.font.size = Pt(9)
            for i, cite in enumerate(section.citations):
                src = evidence_by_key.get(cite)
                label = f"{cite} ({src.source_path})" if src else cite
                r = p.add_run(("; " if i else "") + label)
                r.italic = True
                r.font.size = Pt(9)

        if section.gap_flags:
            p = doc.add_paragraph()
            run = p.add_run("Evidence gap: " + "; ".join(section.gap_flags))
            run.bold = True
            run.font.size = Pt(9)

    if draft.costing:
        doc.add_heading("Costing Precedent (detail)", level=1)
        doc.add_paragraph(f"Recommended model: {draft.costing.recommended_model}")
        doc.add_paragraph(draft.costing.recommendation_rationale)
        if draft.costing.precedent_proposals:
            doc.add_paragraph("Precedent proposals: " + ", ".join(draft.costing.precedent_proposals))

    doc.add_page_break()
    doc.add_heading("Evidence Appendix", level=1)
    for key, item in evidence_by_key.items():
        doc.add_heading(key, level=2)
        doc.add_paragraph(f"Source: {item.source_path} (client: {item.client or 'n/a'})")
        doc.add_paragraph(item.text)

    doc.save(out_path)
    return out_path
