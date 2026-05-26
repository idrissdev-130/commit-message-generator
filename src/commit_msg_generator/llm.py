from __future__ import annotations

import json
import os
from typing import Any

from commit_msg_generator.models import ALLOWED_TYPES, CommitMessage
from commit_msg_generator.prompts import SYSTEM_PROMPT, build_user_prompt


DEFAULT_MODEL = "gpt-4o-mini"

COMMIT_MESSAGE_SCHEMA: dict[str, Any] = {
    "name": "commit_message",
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "type": {
                "type": "string",
                "enum": sorted(ALLOWED_TYPES),
                "description": "Conventional Commit type.",
            },
            "scope": {
                "type": ["string", "null"],
                "description": "Optional scope without parentheses.",
            },
            "description": {
                "type": "string",
                "description": "Short imperative description.",
            },
            "body": {
                "type": ["string", "null"],
                "description": "Optional body with useful context.",
            },
            "breaking_change": {
                "type": ["string", "null"],
                "description": "Optional breaking change explanation.",
            },
        },
        "required": ["type", "scope", "description", "body", "breaking_change"],
    },
    "strict": True,
}


class LLMError(RuntimeError):
    """Raised when the model cannot produce a valid commit message."""


def generate_commit_message(
    diff: str,
    *,
    model: str | None = None,
    feedback: str | None = None,
    previous_message: str | None = None,
    client: Any | None = None,
) -> CommitMessage:
    openai_client = client or _build_openai_client()
    selected_model = model or os.getenv("OPENAI_MODEL", DEFAULT_MODEL)

    try:
        response = openai_client.chat.completions.create(
            model=selected_model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": build_user_prompt(
                        diff,
                        feedback=feedback,
                        previous_message=previous_message,
                    ),
                },
            ],
            response_format={
                "type": "json_schema",
                "json_schema": COMMIT_MESSAGE_SCHEMA,
            },
        )
    except Exception as exc:  # OpenAI exposes several transport and API exceptions.
        raise LLMError(f"OpenAI request failed: {exc}") from exc

    content = response.choices[0].message.content
    if not content:
        raise LLMError("OpenAI returned an empty response.")

    try:
        payload = json.loads(content)
        return CommitMessage.from_payload(payload)
    except (json.JSONDecodeError, ValueError, TypeError) as exc:
        raise LLMError(f"OpenAI returned an invalid structured response: {exc}") from exc


def _build_openai_client() -> Any:
    try:
        from dotenv import load_dotenv
        from openai import OpenAI
    except ModuleNotFoundError as exc:
        raise LLMError(
            "Missing dependencies. Install the project with `pip install -e .` before using LLM mode."
        ) from exc

    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        raise LLMError("OPENAI_API_KEY is missing. Add it to your environment or a .env file.")

    return OpenAI()
