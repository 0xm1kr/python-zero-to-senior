"""GET /api/lessons and GET /api/lessons/{id}."""

from __future__ import annotations

from http import HTTPStatus

from python_tut.api.util import AppState, json_response


def handle_list(state: AppState) -> tuple[int, bytes, str]:
    """Return sidebar summaries for every lesson in catalog order."""
    summaries = [lesson.summary() for lesson in state.lessons.all()]
    return json_response(HTTPStatus.OK, summaries)


def handle_by_id(state: AppState, lesson_id: str) -> tuple[int, bytes, str]:
    """Return the full lesson payload for *lesson_id*, or 404."""
    lesson = state.lessons.by_id(lesson_id)
    if lesson is None:
        return json_response(HTTPStatus.NOT_FOUND, {"error": "not found"})
    return json_response(HTTPStatus.OK, lesson.to_dict())
