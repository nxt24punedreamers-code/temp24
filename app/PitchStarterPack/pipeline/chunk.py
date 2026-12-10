"""Groups parsed docx blocks into sections, then splits sections into
embedding-sized chunks, carrying heading/client metadata along for citations.
"""

import re
from dataclasses import dataclass

from pipeline.docparse import ParsedDoc

CHUNK_CHARS = 1000
CHUNK_OVERLAP = 150

CLIENT_RE = re.compile(r"^Client:\s*(.+)$", re.IGNORECASE)


@dataclass
class Chunk:
    heading: str
    text: str
    client: str | None


def _group_into_sections(doc: ParsedDoc) -> list[tuple[str, str, str | None]]:
    """Returns (heading, section_text, client) tuples."""
    sections: list[tuple[str, list[str], str | None]] = []
    current_heading = doc.title or "Document"
    current_client = None
    current_texts: list[str] = []

    def flush():
        if current_texts:
            sections.append((current_heading, list(current_texts), current_client))

    for block in doc.blocks:
        heading = " > ".join(block.heading_path) if block.heading_path else (doc.title or "Document")
        m = CLIENT_RE.match(block.text)
        if heading != current_heading:
            flush()
            current_texts.clear()
            current_heading = heading
            current_client = None
        if m:
            current_client = m.group(1).strip()
        current_texts.append(block.text)

    flush()
    return [(h, "\n".join(texts), client) for h, texts, client in sections]


def chunk_document(doc: ParsedDoc) -> list[Chunk]:
    chunks: list[Chunk] = []
    for heading, text, client in _group_into_sections(doc):
        if len(text) <= CHUNK_CHARS:
            chunks.append(Chunk(heading=heading, text=text, client=client))
            continue
        start = 0
        while start < len(text):
            end = min(start + CHUNK_CHARS, len(text))
            chunks.append(Chunk(heading=heading, text=text[start:end], client=client))
            if end == len(text):
                break
            start = end - CHUNK_OVERLAP
    return chunks
