"""Walks RFP_Dataset/{Casestudy,Proposal Responses,Resume} and loads every
.docx into the DuckDB knowledge store as embedded, cited chunks.

Usage:
    uv run python -m pipeline.ingest [--dataset-dir PATH] [--reset]
"""

import argparse
import os
import sys

from pipeline.chunk import chunk_document
from pipeline.docparse import parse_docx
from pipeline.store import ensure_index, get_connection, insert_chunk

DOC_TYPE_DIRS = {
    "Casestudy": "credential",
    "Proposal Responses": "proposal_response",
    "Resume": "resume",
}


def ingest_dataset(dataset_dir: str, reset: bool = False) -> int:
    con = get_connection()
    if reset:
        con.execute("DELETE FROM chunks")

    total = 0
    for dirname, doc_type in DOC_TYPE_DIRS.items():
        folder = os.path.join(dataset_dir, dirname)
        if not os.path.isdir(folder):
            print(f"skip (not found): {folder}", file=sys.stderr)
            continue
        for fname in sorted(os.listdir(folder)):
            if not fname.lower().endswith(".docx"):
                continue
            path = os.path.join(folder, fname)
            doc_id = os.path.splitext(fname)[0]

            existing = con.execute(
                "SELECT COUNT(*) FROM chunks WHERE doc_id = ? AND doc_type = ?", [doc_id, doc_type]
            ).fetchone()[0]
            if existing and not reset:
                continue

            parsed = parse_docx(path)
            chunks = chunk_document(parsed)
            for c in chunks:
                insert_chunk(
                    con,
                    doc_id=doc_id,
                    doc_type=doc_type,
                    source_path=path,
                    heading=c.heading,
                    client=c.client,
                    access_level="approved",
                    text=c.text,
                )
            total += len(chunks)
            print(f"ingested {fname} -> {len(chunks)} chunks ({doc_type})")

    ensure_index(con)
    print(f"done. total chunks inserted this run: {total}")
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dataset-dir",
        default=os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "RFP_Dataset"),
    )
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    ingest_dataset(os.path.abspath(args.dataset_dir), reset=args.reset)
