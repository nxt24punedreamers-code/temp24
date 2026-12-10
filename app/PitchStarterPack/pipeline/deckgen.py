"""Pitch Deck Generator: Creates PowerPoint, Word, and PDF files

Generates a creative, professional pitch deck (PPTX) with:
- Title slide with the brand story hook
- Executive summary
- Understanding (client's challenge)
- Proposed approach (with evidence)
- Team & credentials
- Commercial (costing) slide
- Timeline & next steps

Also exports as final Word doc and PDF.
"""

import os
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml.shared import Inches, Pt, RGBColor
from docx.shared import Pt, RGBColor
from pptx import Presentation
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from pipeline.schemas import DraftProposal, RFPExtraction, EvidenceItem, CostingRecommendation
from pipeline.agent5_storytelling import BrandStory


def _add_slide_with_title_content(prs: Presentation, title: str, content: str) -> None:
    """Add a slide with title and bullet-point content."""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    body_shape = slide.placeholders[1]

    title_shape.text = title
    text_frame = body_shape.text_frame
    text_frame.clear()

    for line in content.split("\n"):
        if line.strip():
            p = text_frame.add_paragraph()
            p.text = line.strip()
            p.level = 0
            p.font.size = Pt(16)


def _hex_to_rgb(hex_color: str):
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def generate_pitch_deck(
    pptx_path: str,
    docx_path: str,
    rfp: RFPExtraction,
    draft: DraftProposal,
    brand_story: BrandStory,
    costing: CostingRecommendation,
    evidence_pool: list[EvidenceItem] | None = None,
) -> tuple[str, str]:
    """
    Generate PPTX and DOCX pitch deck files.

    Returns:
        (pptx_path, docx_path)
    """
    evidence_pool = evidence_pool or []

    # =========================================================================
    # POWERPOINT DECK
    # =========================================================================

    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # --- Slide 1: Title Slide (with brand story hook) ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = tuple([int(x) for x in [35, 47, 62]])  # Navy

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(2))
    title_frame = title_box.text_frame
    title_frame.word_wrap = True
    p = title_frame.paragraphs[0]
    p.text = brand_story.opening_hook
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = tuple([255, 153, 0])  # Orange

    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.2), Inches(9), Inches(1.5))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.word_wrap = True
    p = subtitle_frame.paragraphs[0]
    p.text = f"Proposal for {rfp.client_name or 'The Client'}"
    p.font.size = Pt(24)
    p.font.color.rgb = tuple([255, 255, 255])

    # --- Slide 2: The Narrative ---
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    title = slide.shapes.title
    title.text = "Our Story"
    body_shape = slide.placeholders[1]
    text_frame = body_shape.text_frame
    text_frame.clear()
    p = text_frame.paragraphs[0]
    p.text = brand_story.narrative
    p.font.size = Pt(16)
    p.level = 0

    # --- Slide 3: Client's Challenge ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    body_shape = slide.placeholders[1]
    title_shape.text = "Your Challenge"
    text_frame = body_shape.text_frame
    text_frame.clear()

    for goal in rfp.goals or []:
        p = text_frame.add_paragraph()
        p.text = goal
        p.level = 0
        p.font.size = Pt(16)

    if rfp.background:
        p = text_frame.add_paragraph()
        p.text = f"Context: {rfp.background[:150]}"
        p.level = 0
        p.font.size = Pt(14)

    # --- Slide 4: Key Differentiators ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    body_shape = slide.placeholders[1]
    title_shape.text = "Why We're Uniquely Positioned"
    text_frame = body_shape.text_frame
    text_frame.clear()

    for diff in brand_story.differentiators:
        p = text_frame.add_paragraph()
        p.text = diff
        p.level = 0
        p.font.size = Pt(16)

    # --- Slide 5: Our Approach ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    body_shape = slide.placeholders[1]
    title_shape.text = "Our Proposed Approach"
    text_frame = body_shape.text_frame
    text_frame.clear()

    for section in draft.sections[:5]:  # First 5 sections
        p = text_frame.add_paragraph()
        p.text = section["heading"]
        p.level = 0
        p.font.size = Pt(16)
        p.font.bold = True

    # --- Slide 6: Track Record ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    body_shape = slide.placeholders[1]
    title_shape.text = "Proven Track Record"
    text_frame = body_shape.text_frame
    text_frame.clear()

    if evidence_pool:
        for ev in evidence_pool[:4]:
            p = text_frame.add_paragraph()
            p.text = f"{ev['doc_id']}: {ev['heading'][:60]}"
            p.level = 0
            p.font.size = Pt(14)

    # --- Slide 7: Costing ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    body_shape = slide.placeholders[1]
    title_shape.text = "Commercial Approach"
    text_frame = body_shape.text_frame
    text_frame.clear()

    p = text_frame.add_paragraph()
    p.text = f"Pricing Model: {costing.get('recommended_model', 'Fixed Price')}"
    p.level = 0
    p.font.size = Pt(18)
    p.font.bold = True

    p = text_frame.add_paragraph()
    p.text = costing.get("recommendation_rationale", "")
    p.level = 1
    p.font.size = Pt(14)

    # --- Slide 8: Closing ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = tuple([35, 47, 62])  # Navy

    closing_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(2.5))
    closing_frame = closing_box.text_frame
    closing_frame.word_wrap = True
    p = closing_frame.paragraphs[0]
    p.text = brand_story.closing_statement
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = tuple([255, 153, 0])  # Orange

    next_steps_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.2), Inches(9), Inches(1))
    next_steps_frame = next_steps_box.text_frame
    p = next_steps_frame.paragraphs[0]
    p.text = "Let's talk next steps."
    p.font.size = Pt(20)
    p.font.color.rgb = tuple([255, 255, 255])

    prs.save(pptx_path)

    # =========================================================================
    # WORD DOCUMENT (Final Proposal with all details)
    # =========================================================================

    doc = Document()

    # Title
    title = doc.add_heading(draft["title"], level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Subtitle
    subtitle = doc.add_paragraph(f"Proposal for {rfp.client_name or 'The Client'}")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_format = subtitle.runs[0]
    subtitle_format.font.size = Pt(14)
    subtitle_format.font.italic = True

    # Brand Story Section
    doc.add_heading("Our Story", level=1)
    doc.add_paragraph(brand_story.opening_hook).runs[0].font.bold = True
    doc.add_paragraph(brand_story.narrative)

    # Key Themes
    doc.add_heading("Why We're Uniquely Positioned", level=2)
    for theme in brand_story.key_themes:
        doc.add_heading(theme.theme, level=3)
        for point in theme.supporting_points:
            doc.add_paragraph(point, style="List Bullet")

    # Client Context
    doc.add_heading("Your Challenge", level=1)
    doc.add_paragraph(f"**Client:** {rfp.client_name or 'TBD'}")
    doc.add_paragraph(f"**Industry:** {rfp.industry or 'TBD'}")
    if rfp.background:
        doc.add_paragraph(f"**Background:** {rfp.background}")
    if rfp.goals:
        doc.add_heading("Key Goals", level=2)
        for goal in rfp.goals:
            doc.add_paragraph(goal, style="List Bullet")

    # Proposed Approach
    doc.add_heading("Our Proposed Approach", level=1)
    for section in draft["sections"]:
        doc.add_heading(section["heading"], level=2)
        doc.add_paragraph(section["content"])
        if section.get("citations"):
            doc.add_paragraph(f"**Sources:** {'; '.join(section['citations'])}")
        if section.get("gap_flags"):
            doc.add_paragraph(f"⚠️ **Gaps:** {'; '.join(section['gap_flags'])}")

    # Costing
    doc.add_heading("Commercial Approach", level=1)
    doc.add_paragraph(f"**Pricing Model:** {costing.get('recommended_model', 'Fixed Price')}")
    doc.add_paragraph(costing.get("recommendation_rationale", ""))

    # Evidence Appendix
    doc.add_page_break()
    doc.add_heading("Appendix: Evidence & Credentials", level=1)
    if evidence_pool:
        for ev in evidence_pool:
            doc.add_heading(f"{ev['doc_id']}: {ev['heading']}", level=2)
            doc.add_paragraph(ev["text"])
            if ev.get("source_path"):
                doc.add_paragraph(f"_Source: {ev['source_path']}_").runs[0].font.italic = True

    doc.save(docx_path)

    return pptx_path, docx_path


if __name__ == "__main__":
    # Demo
    from pipeline.agent5_storytelling import BrandStory

    sample_story = BrandStory(
        opening_hook="Transforming retail through cloud-first thinking.",
        narrative="We believe the future of retail is omnichannel, data-driven, and customer-centric.",
        key_themes=[],
        differentiators=["10+ years in cloud transformation", "98% on-time delivery"],
        closing_statement="Let's build the future of retail together.",
    )

    sample_rfp = RFPExtraction(
        client_name="Acme Retail",
        industry="Retail",
        background="Multi-channel retailer seeking modernization",
        goals=["Modernize legacy systems"],
        scope_areas=["Cloud", "Analytics"],
        deliverables=[],
        timeline_or_deadlines=[],
        budget_signals=[],
        evaluation_criteria=[],
        key_questions=[],
    )

    sample_draft = DraftProposal(
        title="Digital Transformation Proposal",
        client_name="Acme Retail",
        sections=[{"heading": "Phase 1", "content": "Migration plan", "section_id": "p1", "citations": [], "gap_flags": []}],
        costing={
            "recommended_model": "Fixed Price",
            "options_considered": [],
            "recommendation_rationale": "Best fit for scope.",
        },
    )

    pptx, docx = generate_pitch_deck(
        "/tmp/deck.pptx",
        "/tmp/proposal.docx",
        sample_rfp,
        sample_draft,
        sample_story,
        sample_draft["costing"],
    )
    print(f"Generated: {pptx}, {docx}")
