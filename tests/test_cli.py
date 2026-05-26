from pathlib import Path

import pytest

from commit_msg_generator import cli
from commit_msg_generator.models import CommitMessage


SAMPLE_DIFF = """diff --git a/src/app.py b/src/app.py
index 1111111..2222222 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1 +1,2 @@
+print("hello")
"""


def test_suggest_prints_generated_message(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(cli, "get_staged_diff", lambda cwd=None: SAMPLE_DIFF)
    monkeypatch.setattr(
        cli,
        "generate_commit_message",
        lambda diff, model=None, feedback=None, previous_message=None: CommitMessage(
            type="feat",
            scope="cli",
            description="add greeting output",
        ),
    )

    exit_code = cli.main(["suggest", "--no-interactive"])

    assert exit_code == 0
    assert "feat(cli): add greeting output" in capsys.readouterr().out


def test_regenerate_sends_feedback_and_previous_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    args = cli.build_parser().parse_args(["suggest"])
    first_message = CommitMessage(
        type="feat",
        scope="cli",
        description="add commit message generator",
    )
    captured: dict[str, str | None] = {}

    def fake_generate_commit_message(
        diff: str,
        model: str | None = None,
        feedback: str | None = None,
        previous_message: str | None = None,
    ) -> CommitMessage:
        captured["feedback"] = feedback
        captured["previous_message"] = previous_message
        return CommitMessage(type="feat", scope="cli", description="add detailed commit suggestions")

    monkeypatch.setattr(cli, "generate_commit_message", fake_generate_commit_message)

    regenerated = cli._generate(
        SAMPLE_DIFF,
        args,
        feedback="Plus de precision sur le projet",
        previous_message=first_message,
    )

    assert regenerated.description == "add detailed commit suggestions"
    assert captured["feedback"] == "Plus de precision sur le projet"
    assert captured["previous_message"] == "feat(cli): add commit message generator"


def test_hook_writes_message_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    message_file = tmp_path / "COMMIT_EDITMSG"
    monkeypatch.setattr(cli, "get_staged_diff", lambda cwd=None: SAMPLE_DIFF)

    exit_code = cli.main(["hook", "--offline", "--message-file", str(message_file)])

    assert exit_code == 0
    assert message_file.read_text(encoding="utf-8").startswith("chore(src): update 1 file")
