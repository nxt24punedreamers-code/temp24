"""Agent 1: extracts the client ask from an RFP (.docx) into structured JSON.

Parses text + tables deterministically (pipeline.docparse), flags any
embedded images for human review (no OCR/vision pass is wired up since the
sample dataset has none), then asks Claude to structure the raw text.
"""

from strands import Agent

from model.load import load_model
from pipeline.docparse import parse_docx
from pipeline.schemas import RFPExtraction

SYSTEM_PROMPT = """\
You are an RFP analyst. You will be given the raw text of a Request for \
Proposal document (headings, paragraphs, and table rows in reading order). \
Extract ONLY what is stated or clearly implied in the text - never invent \
clients, numbers, or requirements that are not present. If a field has no \
basis in the text, leave it empty rather than guessing.
"""


def _render_blocks_for_prompt(parsed) -> str:
    lines = [f"# {parsed.title}"] if parsed.title else []
    last_heading = None
    for block in parsed.blocks:
        heading = " > ".join(block.heading_path)
        if heading != last_heading:
            lines.append(f"\n## {heading}")
            last_heading = heading
        prefix = "- " if block.kind == "table_row" else ""
        lines.append(f"{prefix}{block.text}")
    return "\n".join(lines)


def extract_rfp(path: str) -> dict:
    """Returns {"extraction": RFPExtraction, "has_images": bool, "raw_text": str}."""
    parsed = parse_docx(path)
    raw_text = _render_blocks_for_prompt(parsed)

    agent = Agent(model=load_model(), system_prompt=SYSTEM_PROMPT)
    result = agent(
        f"Extract the structured RFP data from this document:\n\n{raw_text}",
        structured_output_model=RFPExtraction,
    )

    return {
        "extraction": result.structured_output,
        "has_images": parsed.has_images,
        "raw_text": raw_text,
    }


if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else None
    if not path:
        raise SystemExit("usage: python -m pipeline.agent1_extract <path-to-rfp.docx>")
    out = extract_rfp(path)
    print(out["extraction"].model_dump_json(indent=2))
    if out["has_images"]:
        print("\n[note] document contains embedded images - not analyzed (no vision pass wired up)")
