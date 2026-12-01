"""Shared bounded JSON retrieval and input validation."""
import json
import base64
import ssl
import certifi
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


def fetch_records(url):
    """Fetch a JSON array over HTTP(S); never silently substitute demo data."""
    if urlsplit(url).scheme not in {"http", "https"}:
        raise ValueError("API URL must use http or https")
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "books-scores-demo/1.0"})
    with urlopen(request, timeout=15, context=ssl.create_default_context(cafile=certifi.where())) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("API response exceeds 2 MB")
    payload = json.loads(raw)
    # GitHub's Contents REST endpoint wraps the file in a base64 JSON object.
    if isinstance(payload, dict) and payload.get("encoding") == "base64" and isinstance(payload.get("content"), str):
        payload = json.loads(base64.b64decode(payload["content"], validate=False))
    records = payload
    if not isinstance(records, list):
        raise ValueError("Expected a JSON array")
    return records


def text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")
    return value.strip()
