"""Generic .docx parsing: walks the document body in order (paragraphs and
tables interleaved) and emits text blocks tagged with the nearest heading.
Works for both narrative docs (case studies, proposals) and table-only docs
(resumes laid out as a single two-column table).
"""

from dataclasses import dataclass, field

import docx
from docx.document import Document as _Document
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph


@dataclass
class Block:
    heading_path: tuple[str, ...]
    text: str
    kind: str  # "paragraph" | "table_row"


@dataclass
class ParsedDoc:
    title: str
    blocks: list[Block] = field(default_factory=list)
    has_images: bool = False


HEADING_STYLES = {"Title", "Heading 1", "Heading 2", "Heading 3", "Heading 4"}


def _iter_block_items(parent):
    """Yield paragraphs and tables in document order."""
    if isinstance(parent, _Document):
        parent_elm = parent.element.body
    elif isinstance(parent, _Cell):
        parent_elm = parent._tc
    else:
        raise ValueError("unsupported parent type")

    for child in parent_elm.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def _table_to_blocks(table: Table, heading_path: tuple[str, ...]) -> list[Block]:
    blocks = []
    for row in table.rows:
        cells = [c.text.strip() for c in row.cells]
        # Collapse duplicate merged cells while preserving column order.
        seen, deduped = set(), []
        for c in cells:
            if c and c not in seen:
                seen.add(c)
                deduped.append(c)
        text = " | ".join(deduped)
        if text:
            blocks.append(Block(heading_path=heading_path, text=text, kind="table_row"))
    return blocks


def parse_docx(path: str) -> ParsedDoc:
    document = docx.Document(path)

    title = ""
    heading_stack: list[tuple[int, str]] = []  # (level, text)
    blocks: list[Block] = []

    def level_of(style_name: str) -> int:
        return {"Title": 0, "Heading 1": 1, "Heading 2": 2, "Heading 3": 3, "Heading 4": 4}[style_name]

    for item in _iter_block_items(document):
        if isinstance(item, Paragraph):
            text = item.text.strip()
            if not text:
                continue
            style = item.style.name if item.style else "Normal"
            if style in HEADING_STYLES:
                lvl = level_of(style)
                heading_stack = [h for h in heading_stack if h[0] < lvl]
                heading_stack.append((lvl, text))
                if style == "Title" and not title:
                    title = text
                continue
            heading_path = tuple(h[1] for h in heading_stack)
            blocks.append(Block(heading_path=heading_path, text=text, kind="paragraph"))
        else:  # Table
            heading_path = tuple(h[1] for h in heading_stack)
            blocks.extend(_table_to_blocks(item, heading_path))

    has_images = bool(document.inline_shapes)

    return ParsedDoc(title=title or "", blocks=blocks, has_images=has_images)
