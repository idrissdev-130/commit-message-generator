from commit_msg_generator.diff import heuristic_commit_message, limit_diff


DOCS_DIFF = """diff --git a/README.md b/README.md
index 1111111..2222222 100644
--- a/README.md
+++ b/README.md
@@ -1,2 +1,3 @@
 # Project
+New documentation line.
"""


def test_limit_diff_marks_large_diff_as_truncated() -> None:
    large_diff = DOCS_DIFF + "\n".join(f"+line {index}" for index in range(1000))

    limited = limit_diff(large_diff, max_chars=800)

    assert limited.truncated is True
    assert limited.original_chars == len(large_diff)
    assert "[Diff truncated:" in limited.content
    assert len(limited.content) <= 900


def test_heuristic_commit_message_detects_documentation_changes() -> None:
    message = heuristic_commit_message(DOCS_DIFF)

    assert message.type == "docs"
    assert message.description == "update documentation"
