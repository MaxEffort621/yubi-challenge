"""Validate and normalize structured conversation transcripts."""
from copy import deepcopy
from typing import Any


class IngestionError(ValueError):
    """Raised when a transcript does not match the expected schema."""


ALLOWED_SPEAKERS = {"agent", "customer"}


def ingest_conversation(payload: dict[str, Any]) -> dict[str, Any]:
    """Return a validated, normalized copy of a conversation payload."""
    if not isinstance(payload, dict):
        raise IngestionError("conversation must be a JSON object")

    conversation_id = payload.get("conversation_id")
    messages = payload.get("messages")

    if not isinstance(conversation_id, str) or not conversation_id.strip():
        raise IngestionError("conversation_id must be a non-empty string")
    if not isinstance(messages, list) or not messages:
        raise IngestionError("messages must be a non-empty list")

    normalized = deepcopy(payload)
    normalized["conversation_id"] = conversation_id.strip()
    normalized_messages = []

    seen_message_ids = set()
    for index, message in enumerate(messages):
        prefix = f"messages[{index}]"
        if not isinstance(message, dict):
            raise IngestionError(f"{prefix} must be an object")

        message_id = message.get("message_id")
        speaker = message.get("speaker")
        text = message.get("text")

        if not isinstance(message_id, str) or not message_id.strip():
            raise IngestionError(f"{prefix}.message_id must be a non-empty string")
        message_id = message_id.strip()
        if message_id in seen_message_ids:
            raise IngestionError(f"duplicate message_id: {message_id}")
        seen_message_ids.add(message_id)

        if not isinstance(speaker, str) or speaker.strip().lower() not in ALLOWED_SPEAKERS:
            raise IngestionError(f"{prefix}.speaker must be 'agent' or 'customer'")
        if not isinstance(text, str) or not text.strip():
            raise IngestionError(f"{prefix}.text must be a non-empty string")

        clean_message = deepcopy(message)
        clean_message["message_id"] = message_id
        clean_message["speaker"] = speaker.strip().lower()
        clean_message["text"] = " ".join(text.split())
        normalized_messages.append(clean_message)

    normalized["messages"] = normalized_messages
    return normalized
