"""Repair a 1.5B stand briefing so WelcomeBot can parse it."""

import json

from json_object_text import extract_json_object

_MAX_CHARS = 800


def repair_briefing_json(raw: str) -> str:
    """Keep a non-empty briefing string, wrapping raw text when JSON is missing."""
    briefing = _briefing_field(raw)
    if briefing == "":
        briefing = raw.strip()
    if briefing == "":
        raise ValueError("briefing is empty")
    return json.dumps({"briefing": briefing[:_MAX_CHARS]}, ensure_ascii=False)


def _briefing_field(raw: str) -> str:
    try:
        loaded = json.loads(extract_json_object(raw))
    except (ValueError, json.JSONDecodeError):
        return ""
    briefing = loaded.get("briefing")
    if isinstance(briefing, str):
        return briefing.strip()
    return ""
