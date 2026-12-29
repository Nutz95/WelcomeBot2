"""Read a WelcomeBot OpenAI chat body into a ChatTurn."""

import json

from chat_turn import ChatTurn


def parse_chat_request(raw: str) -> ChatTurn:
    """Extract system, user, and schema from the JSON body."""
    loaded = json.loads(raw)
    if not isinstance(loaded, dict):
        raise ValueError("chat body must be an object")
    messages = loaded.get("messages")
    if not isinstance(messages, list):
        raise ValueError("chat body has no messages")
    return ChatTurn(
        system=_role_text(messages, "system"),
        user=_role_text(messages, "user"),
        schema_text=_schema_text(loaded),
    )


def _role_text(messages: list[dict[str, str]], role: str) -> str:
    for item in messages:
        if not isinstance(item, dict):
            continue
        if item.get("role") != role:
            continue
        content = item.get("content")
        if isinstance(content, str) and content.strip() != "":
            return content
    raise ValueError(f"chat body has no {role} message")


def _schema_text(loaded: dict[str, str]) -> str:
    response_format = loaded.get("response_format")
    if not isinstance(response_format, dict):
        return ""
    json_schema = response_format.get("json_schema")
    if not isinstance(json_schema, dict):
        return ""
    schema = json_schema.get("schema")
    if not isinstance(schema, dict):
        return ""
    return json.dumps(schema, ensure_ascii=False)
