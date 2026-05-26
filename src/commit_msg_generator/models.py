from __future__ import annotations

from dataclasses import dataclass
from typing import Any


ALLOWED_TYPES = {
    "feat",
    "fix",
    "docs",
    "style",
    "refactor",
    "perf",
    "test",
    "build",
    "ci",
    "chore",
    "revert",
}


@dataclass(frozen=True)
class CommitMessage:
    """Structured representation of a Conventional Commit message."""

    type: str
    description: str
    scope: str | None = None
    body: str | None = None
    breaking_change: str | None = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "CommitMessage":
        commit_type = str(payload.get("type", "")).strip().lower()
        description = str(payload.get("description", "")).strip()
        scope = _clean_optional(payload.get("scope"))
        body = _clean_optional(payload.get("body"))
        breaking_change = _clean_optional(payload.get("breaking_change"))

        if commit_type not in ALLOWED_TYPES:
            allowed = ", ".join(sorted(ALLOWED_TYPES))
            raise ValueError(f"Unknown commit type '{commit_type}'. Expected one of: {allowed}.")

        if not description:
            raise ValueError("Commit description cannot be empty.")

        return cls(
            type=commit_type,
            scope=scope,
            description=description,
            body=body,
            breaking_change=breaking_change,
        )

    def to_conventional(self) -> str:
        scope = f"({self.scope})" if self.scope else ""
        header = f"{self.type}{scope}: {self.description}"
        sections = [header]

        if self.body:
            sections.append(self.body)

        if self.breaking_change:
            sections.append(f"BREAKING CHANGE: {self.breaking_change}")

        return "\n\n".join(sections)


def _clean_optional(value: Any) -> str | None:
    if value is None:
        return None

    cleaned = str(value).strip()
    return cleaned or None
