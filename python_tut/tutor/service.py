"""Chat use-case orchestrator."""

from __future__ import annotations

import re
from dataclasses import dataclass

from python_tut.lesson.lesson import Lesson, Repository
from python_tut.tutor.provider import Message, Provider

_HTML_TAG = re.compile(r"<[^>]+>")
_TRIPLE_NL = re.compile(r"\n\n\n+")


@dataclass
class Status:
    """Shape returned by ``GET /api/chat/status``."""

    available: bool
    provider: str = ""
    model: str = ""
    hint: str | None = None

    def to_dict(self) -> dict:
        """Serialize for JSON; omit ``hint`` when chat is available."""
        out: dict = {
            "available": self.available,
            "provider": self.provider,
            "model": self.model,
        }
        if self.hint:
            out["hint"] = self.hint
        return out


class Service:
    """Build per-request system prompts and delegate to a ``Provider``."""

    def __init__(
        self,
        provider: Provider | None,
        lessons: Repository,
    ) -> None:
        """Wire optional *provider* (``None`` disables chat) and lesson lookup."""
        self._provider = provider
        self._lessons = lessons

    def status(self) -> Status:
        """Report whether chat is available and which provider/model is active."""
        if self._provider is None:
            return Status(
                available=False,
                hint=(
                    "Set GEMINI_API_KEY (or ANTHROPIC_API_KEY / OPENAI_API_KEY) "
                    "in your environment or .env and restart the server."
                ),
            )
        return Status(
            available=True,
            provider=self._provider.name(),
            model=self._provider.model(),
        )

    def reply(
        self,
        lesson_id: str,
        current_code: str,
        history: list[Message],
    ) -> Message:
        """Produce the next assistant message for the given conversation."""
        if self._provider is None:
            raise RuntimeError("no LLM API key configured")
        lesson = self._lessons.by_id(lesson_id) if lesson_id else None
        system = _build_system_prompt(lesson, current_code)
        text = self._provider.complete(system, history)
        return Message(role="assistant", content=text)


def _build_system_prompt(lesson: Lesson | None, current_code: str) -> str:
    """Assemble the per-request system message from lesson context and editor code."""
    parts = [
        "You are a friendly, concise Python programming tutor helping an experienced "
        "engineer learn Python through an interactive tutorial app. ",
        "Answer questions about Python syntax, idioms, the standard library, typing, "
        "concurrency, and the ecosystem. ",
        "Prefer short, direct answers with small runnable code examples. Always wrap "
        "Python code in ```python fenced blocks. ",
        "If the student appears confused or wrong about something, gently correct them. ",
        "If a question is unrelated to Python, briefly redirect to the lesson.\n\n",
    ]
    if lesson:
        parts.append(
            f"## Current lesson\n\nTitle: {lesson.title}\nCategory: {lesson.category}\n\n"
        )
        desc = _strip_html(lesson.description)
        if desc:
            parts.append(f"Description:\n{desc}\n\n")
        if lesson.code:
            parts.append(
                "Reference code shipped with this lesson:\n```python\n"
                f"{lesson.code}\n```\n\n"
            )
        if lesson.notes:
            parts.append("Key takeaways:\n")
            for note in lesson.notes:
                parts.append(f"- {note}\n")
            parts.append("\n")

    trimmed = current_code.strip()
    reference = lesson.code.strip() if lesson else ""
    if trimmed and trimmed != reference:
        parts.append(
            "The student's CURRENT editor contents (may differ from the reference code):\n"
            f"```python\n{current_code}\n```\n"
        )
    return "".join(parts)


def _strip_html(text: str) -> str:
    """Remove tags and decode common entities for use in the system prompt."""
    out = _HTML_TAG.sub("", text)
    for src, dst in (
        ("&lt;", "<"),
        ("&gt;", ">"),
        ("&amp;", "&"),
        ("&quot;", '"'),
        ("&#39;", "'"),
        ("&nbsp;", " "),
    ):
        out = out.replace(src, dst)
    out = _TRIPLE_NL.sub("\n\n", out)
    return out.strip()
