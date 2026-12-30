"""Read one JSON number without raising on lists, dicts, or booleans."""

from welcomebot.json_value import JsonValue


def json_float(raw: JsonValue) -> float | None:
    """Return a finite JSON number, or None when the value is not numeric."""
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        return None
    return float(raw)
