"""Pull a JSON object out of model text."""

import json
import re

_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_json_object(raw: str) -> str:
    """Return the first JSON object, dropping markdown fences."""
    stripped = raw.strip()
    fenced = _FENCE.search(stripped)
    if fenced is not None:
        stripped = fenced.group(1).strip()
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no json object in model text")
    text = stripped[start : end + 1]
    loaded = json.loads(text, strict=False)
    if not isinstance(loaded, dict):
        raise ValueError("model text must be an object")
    return json.dumps(loaded, ensure_ascii=False)


def json_object_complete(raw: str) -> bool:
    """True when the reply already contains one parseable JSON object."""
    try:
        extract_json_object(raw)
    except (ValueError, json.JSONDecodeError):
        return False
    return True
