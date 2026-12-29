"""Repair a camera JSON reply for the requested WelcomeBot schema."""

import json

from briefing_repair import repair_briefing_json
from json_object_text import extract_json_object
from step_repair import repair_step_json


def repair_reply(raw: str, schema_text: str) -> str:
    """Repair briefing or dialogue JSON. Leave unknown objects as extracted."""
    if '"briefing"' in schema_text:
        try:
            return repair_briefing_json(raw)
        except ValueError:
            return raw
    return _repair_step_or_raw(raw)


def _repair_step_or_raw(raw: str) -> str:
    try:
        loaded = extract_json_object(raw)
    except ValueError:
        return raw
    try:
        parsed = json.loads(loaded)
    except json.JSONDecodeError:
        return loaded
    if isinstance(parsed, dict) and _looks_like_step(parsed):
        try:
            return repair_step_json(loaded)
        except ValueError:
            return loaded
    return loaded


def _looks_like_step(parsed: dict[str, str]) -> bool:
    return (
        parsed.get("kind") in {"ask", "finish"}
        or "prompt" in parsed
        or "choices" in parsed
        or "stand_indexes" in parsed
    )
