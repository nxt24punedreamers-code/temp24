"""DuckDB-backed local knowledge store: embeds chunks with Bedrock Titan Embed
v2 and runs cosine-similarity semantic search via the VSS extension.
"""

import json
import os
import threading

import boto3
import duckdb

EMBED_MODEL_ID = "amazon.titan-embed-text-v2:0"
EMBED_DIM = 1024

DB_PATH = os.environ.get("PITCH_DB_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "knowledge.duckdb"))

_lock = threading.Lock()
_bedrock = None


def _region() -> str:
    return os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or "us-west-2"


def _bedrock_client():
    global _bedrock
    if _bedrock is None:
        _bedrock = boto3.client("bedrock-runtime", region_name=_region())
    return _bedrock


def embed_text(text: str) -> list[float]:
    body = json.dumps({"inputText": text[:8000], "dimensions": EMBED_DIM, "normalize": True})
    resp = _bedrock_client().invoke_model(modelId=EMBED_MODEL_ID, body=body)
    payload = json.loads(resp["body"].read())
    return payload["embedding"]


def get_connection() -> duckdb.DuckDBPyConnection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = duckdb.connect(DB_PATH)
    con.execute("INSTALL vss")
    con.execute("LOAD vss")
    con.execute("SET hnsw_enable_experimental_persistence = true")
    con.execute(
        f"""
        CREATE TABLE IF NOT EXISTS chunks (
            chunk_id BIGINT PRIMARY KEY,
            doc_id VARCHAR,
            doc_type VARCHAR,
            source_path VARCHAR,
            heading VARCHAR,
            client VARCHAR,
            access_level VARCHAR,
            text VARCHAR,
            embedding FLOAT[{EMBED_DIM}]
        )
        """
    )
    return con


def ensure_index(con: duckdb.DuckDBPyConnection) -> None:
    existing = con.execute(
        "SELECT index_name FROM duckdb_indexes() WHERE index_name = 'chunks_hnsw_idx'"
    ).fetchall()
    if not existing:
        con.execute(
            "CREATE INDEX chunks_hnsw_idx ON chunks USING HNSW (embedding) WITH (metric = 'cosine')"
        )


def next_chunk_id(con: duckdb.DuckDBPyConnection) -> int:
    row = con.execute("SELECT COALESCE(MAX(chunk_id), 0) FROM chunks").fetchone()
    return (row[0] or 0) + 1


def insert_chunk(
    con: duckdb.DuckDBPyConnection,
    doc_id: str,
    doc_type: str,
    source_path: str,
    heading: str,
    client: str | None,
    access_level: str,
    text: str,
) -> None:
    embedding = embed_text(text)
    chunk_id = next_chunk_id(con)
    con.execute(
        "INSERT INTO chunks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [chunk_id, doc_id, doc_type, source_path, heading, client, access_level, text, embedding],
    )


def semantic_search(
    con: duckdb.DuckDBPyConnection,
    query: str,
    doc_types: list[str] | None = None,
    access_levels: list[str] | None = ("approved",),
    top_k: int = 8,
) -> list[dict]:
    query_embedding = embed_text(query)
    clauses = []
    params: list = [query_embedding]
    if doc_types:
        clauses.append(f"doc_type IN ({','.join('?' * len(doc_types))})")
        params.extend(doc_types)
    if access_levels:
        clauses.append(f"access_level IN ({','.join('?' * len(access_levels))})")
        params.extend(access_levels)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(top_k)

    sql = f"""
        SELECT chunk_id, doc_id, doc_type, source_path, heading, client, text,
               array_cosine_distance(embedding, ?::FLOAT[{EMBED_DIM}]) AS distance
        FROM chunks
        {where}
        ORDER BY distance ASC
        LIMIT ?
    """
    rows = con.execute(sql, params).fetchall()
    cols = [d[0] for d in con.description]
    return [dict(zip(cols, row)) for row in rows]


def count_chunks(con: duckdb.DuckDBPyConnection) -> int:
    return con.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
