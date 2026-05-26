from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from commit_msg_generator.models import CommitMessage


@dataclass(frozen=True)
class LimitedDiff:
    content: str
    original_chars: int
    included_chars: int
    truncated: bool
    omitted_sections: int = 0


def limit_diff(diff: str, max_chars: int = 12_000) -> LimitedDiff:
    """Keep the prompt under control while preserving each file header first."""
    if max_chars < 500:
        raise ValueError("max_chars must be at least 500.")

    original_chars = len(diff)
    if original_chars <= max_chars:
        return LimitedDiff(
            content=diff,
            original_chars=original_chars,
            included_chars=original_chars,
            truncated=False,
        )

    sections = _split_diff_sections(diff)
    budget = max_chars - 220
    chunks: list[str] = []
    used = 0
    omitted_sections = 0

    for section in sections:
        remaining = budget - used
        if remaining <= 0:
            omitted_sections += 1
            continue

        if len(section) <= remaining:
            chunks.append(section)
            used += len(section)
            continue

        chunks.append(_truncate_section(section, remaining))
        used = budget

    content = "\n".join(chunk.rstrip() for chunk in chunks if chunk.strip())
    omitted_note = (
        f"\n\n[Diff truncated: {original_chars - len(content)} characters omitted"
        f" across {omitted_sections} file section(s).]"
    )
    content = f"{content.rstrip()}{omitted_note}"

    return LimitedDiff(
        content=content,
        original_chars=original_chars,
        included_chars=len(content),
        truncated=True,
        omitted_sections=omitted_sections,
    )


def heuristic_commit_message(diff: str) -> CommitMessage:
    """Offline fallback used to understand the CLI flow before calling an LLM."""
    changed_files = _changed_files(diff)
    if not changed_files:
        return CommitMessage(type="chore", description="update project files")

    commit_type = _guess_type(changed_files)
    scope = _guess_scope(changed_files)
    plural = "file" if len(changed_files) == 1 else "files"
    description = f"update {len(changed_files)} {plural}"

    if commit_type == "docs":
        description = "update documentation"
    elif commit_type == "test":
        description = "update tests"
    elif commit_type == "build":
        description = "update build configuration"

    return CommitMessage(
        type=commit_type,
        scope=scope,
        description=description,
        body="Generated offline from the staged diff. Use the LLM mode for a more precise message.",
    )


def _split_diff_sections(diff: str) -> list[str]:
    sections = re.split(r"(?=^diff --git )", diff, flags=re.MULTILINE)
    return [section.strip() for section in sections if section.strip()]


def _truncate_section(section: str, max_chars: int) -> str:
    if max_chars <= 120:
        return "[File diff omitted because the diff budget was exhausted.]"

    header_lines: list[str] = []
    body_lines: list[str] = []
    for line in section.splitlines():
        if line.startswith(("diff --git", "index ", "--- ", "+++ ", "@@ ")):
            header_lines.append(line)
        else:
            body_lines.append(line)

    header = "\n".join(header_lines)
    remaining = max_chars - len(header) - 80
    if remaining <= 0:
        return f"{section[:max_chars - 70].rstrip()}\n[File diff truncated.]"

    body = "\n".join(body_lines)
    return f"{header}\n{body[:remaining].rstrip()}\n[File diff truncated.]"


def _changed_files(diff: str) -> list[str]:
    files: list[str] = []
    for match in re.finditer(r"^\+\+\+ b/(.+)$", diff, flags=re.MULTILINE):
        path = match.group(1).strip()
        if path != "/dev/null":
            files.append(path)
    return files


def _guess_type(paths: list[str]) -> str:
    lowered = [path.lower() for path in paths]
    if all(path.endswith((".md", ".rst", ".txt")) or "docs/" in path for path in lowered):
        return "docs"
    if all("test" in path or path.endswith(("_test.py", ".test.ts", ".spec.ts")) for path in lowered):
        return "test"
    if any(PurePosixPath(path).name in {"pyproject.toml", "package.json", "requirements.txt"} for path in lowered):
        return "build"
    return "chore"


def _guess_scope(paths: list[str]) -> str | None:
    first_parts = {PurePosixPath(path).parts[0] for path in paths if PurePosixPath(path).parts}
    if len(first_parts) == 1:
        scope = next(iter(first_parts)).replace("_", "-")
        return scope if scope not in {".", ""} else None
    return None
