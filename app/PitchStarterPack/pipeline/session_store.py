"""Session state for the pitch pipeline: one session per uploaded RFP, tracked
through extraction -> research -> human picks -> draft -> edits.

Uses DynamoDB when AWS creds + table are available, otherwise falls back to
an in-process dict (fine for a single-process local/dev run).
"""

import os
import threading
import time
import uuid
from typing import Any

import boto3
from botocore.exceptions import ClientError

TABLE_NAME = os.environ.get("PITCH_SESSIONS_TABLE", "PitchStarterPackSessions")


class _InMemoryStore:
    def __init__(self):
        self._data: dict[str, dict] = {}
        self._lock = threading.Lock()

    def put(self, session_id: str, state: dict):
        with self._lock:
            self._data[session_id] = state

    def get(self, session_id: str) -> dict | None:
        with self._lock:
            return self._data.get(session_id)


class _DynamoStore:
    def __init__(self, table_name: str):
        self._table = boto3.resource("dynamodb", region_name=_region()).Table(table_name)

    def put(self, session_id: str, state: dict):
        import json

        self._table.put_item(Item={"session_id": session_id, "state_json": json.dumps(state), "updated_at": int(time.time())})

    def get(self, session_id: str) -> dict | None:
        import json

        resp = self._table.get_item(Key={"session_id": session_id})
        item = resp.get("Item")
        return json.loads(item["state_json"]) if item else None


def _region() -> str:
    return os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or "us-west-2"


def _build_store():
    try:
        dynamodb = boto3.client("dynamodb", region_name=_region())
        dynamodb.describe_table(TableName=TABLE_NAME)
        return _DynamoStore(TABLE_NAME)
    except ClientError:
        return _InMemoryStore()
    except Exception:
        return _InMemoryStore()


_store = _build_store()


def new_session_id() -> str:
    return str(uuid.uuid4())


def save_session(session_id: str, state: dict[str, Any]) -> None:
    _store.put(session_id, state)


def load_session(session_id: str) -> dict[str, Any] | None:
    return _store.get(session_id)
