"""Lesson value object and in-memory repository."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class Lesson:
    """One tutorial unit: metadata, HTML description, starter code, and notes."""

    id: str
    category: str
    title: str
    description: str
    code: str
    notes: list[str] = field(default_factory=list)

    def summary(self) -> dict[str, str]:
        """Return the lightweight sidebar projection (id, title, category)."""
        return {"id": self.id, "title": self.title, "category": self.category}

    def to_dict(self) -> dict:
        """Serialize the full lesson for ``GET /api/lessons/{id}``."""
        return asdict(self)


@dataclass(frozen=True)
class Summary:
    """Sidebar list item — omits description/code to keep payloads small."""

    id: str
    title: str
    category: str


class Repository(Protocol):
    """Access port for lessons; swap implementations without touching HTTP."""

    def all(self) -> list[Lesson]: ...
    def by_id(self, lesson_id: str) -> Lesson | None: ...


class InMemoryRepository:
    """Serve lessons from an in-process list with O(1) id lookups."""

    def __init__(self, items: list[Lesson]) -> None:
        """Build the id → index map once at construction time."""
        self._items = list(items)
        self._index = {lesson.id: i for i, lesson in enumerate(self._items)}

    def all(self) -> list[Lesson]:
        """Return the full ordered catalog."""
        return self._items

    def by_id(self, lesson_id: str) -> Lesson | None:
        """Look up a lesson by id, or ``None`` if unknown."""
        i = self._index.get(lesson_id)
        if i is None:
            return None
        return self._items[i]
