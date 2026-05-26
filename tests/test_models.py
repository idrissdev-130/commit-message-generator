import pytest

from commit_msg_generator.models import CommitMessage


def test_commit_message_formats_header_body_and_breaking_change() -> None:
    message = CommitMessage(
        type="feat",
        scope="cli",
        description="add commit suggestion command",
        body="Reads the staged diff before calling the model.",
        breaking_change="The old command name is no longer supported.",
    )

    assert message.to_conventional() == (
        "feat(cli): add commit suggestion command\n\n"
        "Reads the staged diff before calling the model.\n\n"
        "BREAKING CHANGE: The old command name is no longer supported."
    )


def test_commit_message_rejects_unknown_type() -> None:
    with pytest.raises(ValueError, match="Unknown commit type"):
        CommitMessage.from_payload(
            {
                "type": "feature",
                "scope": None,
                "description": "add command",
                "body": None,
                "breaking_change": None,
            }
        )
