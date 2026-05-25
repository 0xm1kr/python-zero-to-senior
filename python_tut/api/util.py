"""Shared HTTP helpers and app state (no handler imports)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path

from python_tut.lesson.lesson import Repository
from python_tut.runner.runner import Runner
from python_tut.tutor.service import Service


@dataclass
class AppState:
    """Dependency bundle passed into every HTTP handler."""

    lessons: Repository
    runner: Runner
    tutor: Service
    web_root: Path


def json_response(
    status: HTTPStatus,
    payload,
    *,
    content_type: str = "application/json",
) -> tuple[int, bytes, str]:
    """Serialize *payload* to JSON (unless already str/bytes) and return (status, body, type)."""
    if isinstance(payload, (str, bytes)):
        body = payload.encode("utf-8") if isinstance(payload, str) else payload
    else:
        body = json.dumps(payload).encode("utf-8")
        content_type = "application/json"
    return status.value, body, content_type


def read_json_body(body: bytes) -> dict:
    """Parse a JSON object from a POST body; raise ``ValueError`` on bad input."""
    if not body:
        raise ValueError("empty body")
    data = json.loads(body.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("expected object")
    return data
