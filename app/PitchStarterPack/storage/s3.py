"""S3 helpers for persisting uploaded RFPs and generated draft .docx files
beyond the local temp directory (so artifacts survive a restart/redeploy)."""

import os

import boto3

BUCKET = os.environ.get("PITCH_ARTIFACTS_BUCKET", "")


def _region() -> str:
    return os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or "us-west-2"


def _client():
    return boto3.client("s3", region_name=_region())


def enabled() -> bool:
    return bool(BUCKET)


def upload_file(local_path: str, key: str) -> str | None:
    if not enabled():
        return None
    _client().upload_file(local_path, BUCKET, key)
    return f"s3://{BUCKET}/{key}"


def download_file(key: str, local_path: str) -> bool:
    if not enabled():
        return False
    _client().download_file(BUCKET, key, local_path)
    return True
