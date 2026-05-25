"""Ordered curriculum — pedagogical order matters for Next/Prev."""

from __future__ import annotations

from python_tut.lesson.lesson import Lesson
from python_tut.lesson import (
    lessons_algorithms,
    lessons_basics,
    lessons_concurrency,
    lessons_control_flow,
    lessons_data_structures,
    lessons_ecosystem,
    lessons_errors,
    lessons_interview_prep,
    lessons_memory,
    lessons_oop,
    lessons_pitfalls,
    lessons_stdlib,
    lessons_tooling,
    lessons_typing,
    lessons_web,
)


def catalog() -> list[Lesson]:
    """Flatten per-category lesson slices into the sidebar order."""
    groups = [
        # Foundations
        lessons_basics.lessons(),
        lessons_control_flow.lessons(),
        lessons_oop.lessons(),
        lessons_data_structures.lessons(),
        lessons_errors.lessons(),
        lessons_concurrency.lessons(),
        lessons_tooling.lessons(),
        lessons_stdlib.lessons(),
        lessons_web.lessons(),
        lessons_ecosystem.lessons(),
        # Senior / interview track
        lessons_typing.lessons(),
        lessons_memory.lessons(),
        lessons_pitfalls.lessons(),
        lessons_algorithms.lessons(),
        lessons_interview_prep.lessons(),
    ]
    out: list[Lesson] = []
    for g in groups:
        out.extend(g)
    return out
