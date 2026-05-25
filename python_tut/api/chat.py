"""POST /api/chat and GET /api/chat/status."""

from __future__ import annotations

import concurrent.futures
from http import HTTPStatus

from python_tut.api.util import AppState, json_response, read_json_body
from python_tut.tutor.provider import Message

MAX_HISTORY_TURNS = 40
CHAT_TIMEOUT_SECONDS = 60


def handle_status(state: AppState) -> tuple[int, bytes, str]:
    """Report whether an LLM provider is configured and which model is active."""
    return json_response(HTTPStatus.OK, state.tutor.status().to_dict())


def handle(state: AppState, body: bytes) -> tuple[int, bytes, str]:
    """Forward the conversation (plus lesson context) to the tutor service."""
    try:
        data = read_json_body(body)
    except ValueError:
        return _chat_error("bad json", HTTPStatus.BAD_REQUEST)

    lesson_id = data.get("lessonId") or data.get("lesson_id") or ""
    code = data.get("code", "")
    raw_messages = data.get("messages") or []
    if not isinstance(raw_messages, list) or not raw_messages:
        return _chat_error("no messages", HTTPStatus.BAD_REQUEST)

    messages: list[Message] = []
    for m in raw_messages:
        if not isinstance(m, dict):
            continue
        role = m.get("role", "")
        content = m.get("content", "")
        if role and isinstance(content, str):
            messages.append(Message(role=role, content=content))

    if not messages:
        return _chat_error("no messages", HTTPStatus.BAD_REQUEST)

    if len(messages) > MAX_HISTORY_TURNS:
        messages = messages[-MAX_HISTORY_TURNS:]

    if not isinstance(lesson_id, str):
        lesson_id = ""
    if not isinstance(code, str):
        code = ""

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(
                state.tutor.reply,
                lesson_id,
                code,
                messages,
            )
            msg = future.result(timeout=CHAT_TIMEOUT_SECONDS)
    except concurrent.futures.TimeoutError:
        return json_response(HTTPStatus.OK, {"error": "request timed out"})
    except Exception as e:
        return json_response(HTTPStatus.OK, {"error": str(e)})

    return json_response(
        HTTPStatus.OK,
        {"message": {"role": msg.role, "content": msg.content}},
    )


def _chat_error(msg: str, status: HTTPStatus) -> tuple[int, bytes, str]:
    """Return a JSON error object with the given HTTP status."""
    return json_response(status, {"error": msg})
