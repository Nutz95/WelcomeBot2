"""Build one OpenAI-compatible structured chat body."""

import json


def openai_chat_json(
    *,
    model: str,
    system: str,
    user: str,
    schema: dict[str, str],
    schema_name: str,
    max_tokens: int,
    temperature: float,
    reasoning_effort: str,
) -> str:
    """Serialize a json_schema chat request with a reasoning effort."""
    body = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "reasoning_effort": reasoning_effort,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": schema_name,
                "strict": True,
                "schema": schema,
            },
        },
    }
    return json.dumps(body)
