from __future__ import annotations


SYSTEM_PROMPT = """You are a senior software engineer writing commit messages.
Return only JSON matching the requested schema.
Use Conventional Commits.
Prefer concise English.
Do not invent changes that are not visible in the diff."""


def build_user_prompt(
    diff: str,
    feedback: str | None = None,
    previous_message: str | None = None,
) -> str:
    instructions = [
        "Analyze this staged git diff and propose one commit message.",
        "Choose the most accurate Conventional Commit type.",
        "Use a scope only when the diff clearly points to one area.",
        "Keep the description imperative, lowercase, and under 72 characters.",
        "Use body only when it adds useful context.",
    ]

    if previous_message:
        instructions.extend(
            [
                "This is a regeneration request.",
                "Do not return the same commit message as the previous suggestion.",
                "Use the user's feedback to make the next message more useful.",
            ]
        )

    if feedback:
        instructions.append(f"User feedback for regeneration: {feedback}")

    previous_section = []
    if previous_message:
        previous_section = [
            "",
            "Previous suggestion to improve:",
            "```text",
            previous_message,
            "```",
        ]

    return "\n".join(
        [
            "Instructions:",
            *[f"- {instruction}" for instruction in instructions],
            *previous_section,
            "",
            "Staged diff:",
            "```diff",
            diff,
            "```",
        ]
    )
