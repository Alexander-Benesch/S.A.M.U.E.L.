from __future__ import annotations

import json
import urllib.error
import urllib.request

_MAX_RESPONSE_BYTES = 10 * 1024 * 1024  # 10 MB


def http_post(url: str, payload: dict, headers: dict, timeout: int = 60) -> dict:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read(_MAX_RESPONSE_BYTES)
        value = json.loads(body)
        if not isinstance(value, dict):
            raise ValueError("LLM response must be a JSON object")
        return value


def http_get(
    url: str,
    headers: dict | None = None,
    timeout: int = 10,
) -> tuple[int, dict | None]:
    """GET request — returns (status_code, json_body or None on parse-fail)."""
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(_MAX_RESPONSE_BYTES)
            try:
                value = json.loads(body)
                return int(resp.status), value if isinstance(value, dict) else None
            except json.JSONDecodeError:
                return int(resp.status), None
    except urllib.error.HTTPError as e:
        return e.code, None
