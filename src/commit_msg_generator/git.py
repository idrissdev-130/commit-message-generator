from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(RuntimeError):
    """Raised when a git command cannot be executed successfully."""


class NoStagedChangesError(GitError):
    """Raised when there is no staged diff to summarize."""


def run_git(args: list[str], cwd: str | Path | None = None) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", *args],
            cwd=cwd,
            text=True,
            capture_output=True,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GitError("Git is not installed or not available in PATH.") from exc


def ensure_git_repository(cwd: str | Path | None = None) -> None:
    result = run_git(["rev-parse", "--is-inside-work-tree"], cwd=cwd)
    if result.returncode != 0 or result.stdout.strip() != "true":
        raise GitError(_git_error_message(result, "Current directory is not a git repository."))


def get_repo_root(cwd: str | Path | None = None) -> Path:
    result = run_git(["rev-parse", "--show-toplevel"], cwd=cwd)
    if result.returncode != 0:
        raise GitError(_git_error_message(result, "Unable to find git repository root."))

    return Path(result.stdout.strip())


def get_git_path(relative_path: str, cwd: str | Path | None = None) -> Path:
    result = run_git(["rev-parse", "--git-path", relative_path], cwd=cwd)
    if result.returncode != 0:
        raise GitError(_git_error_message(result, f"Unable to resolve git path: {relative_path}."))

    path = Path(result.stdout.strip())
    if not path.is_absolute():
        path = get_repo_root(cwd) / path
    return path


def get_staged_diff(cwd: str | Path | None = None) -> str:
    ensure_git_repository(cwd)
    result = run_git(["diff", "--cached", "--no-ext-diff", "--no-color"], cwd=cwd)
    if result.returncode != 0:
        raise GitError(_git_error_message(result, "Unable to read staged git diff."))

    diff = result.stdout.strip()
    if not diff:
        raise NoStagedChangesError("No staged changes found. Run `git add` before generating a message.")

    return diff


def _git_error_message(result: subprocess.CompletedProcess[str], fallback: str) -> str:
    details = (result.stderr or result.stdout).strip()
    return details or fallback
