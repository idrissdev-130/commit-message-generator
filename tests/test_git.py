import subprocess

import pytest

from commit_msg_generator import git


def test_get_staged_diff_returns_diff(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []

    def fake_run_git(args: list[str], cwd: str | None = None) -> subprocess.CompletedProcess[str]:
        calls.append(args)
        if args == ["rev-parse", "--is-inside-work-tree"]:
            return subprocess.CompletedProcess(args, 0, stdout="true\n", stderr="")
        return subprocess.CompletedProcess(args, 0, stdout="diff --git a/a.py b/a.py\n+print('hi')\n", stderr="")

    monkeypatch.setattr(git, "run_git", fake_run_git)

    assert git.get_staged_diff() == "diff --git a/a.py b/a.py\n+print('hi')"
    assert calls == [
        ["rev-parse", "--is-inside-work-tree"],
        ["diff", "--cached", "--no-ext-diff", "--no-color"],
    ]


def test_get_staged_diff_raises_when_nothing_is_staged(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run_git(args: list[str], cwd: str | None = None) -> subprocess.CompletedProcess[str]:
        if args == ["rev-parse", "--is-inside-work-tree"]:
            return subprocess.CompletedProcess(args, 0, stdout="true\n", stderr="")
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

    monkeypatch.setattr(git, "run_git", fake_run_git)

    with pytest.raises(git.NoStagedChangesError):
        git.get_staged_diff()
