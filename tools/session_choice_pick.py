"""Pick a random visitor zone from a session snapshot."""

import random


def pick_zone(state: dict[str, str], rng: random.Random) -> int | None:
    """Return a guide or answer zone. Skip reset and wait phases."""
    if state.get("input_enabled") is not True:
        return None
    phase = state.get("phase")
    if phase not in {"guide", "ask", "error"}:
        return None
    choices = state.get("choices")
    if not isinstance(choices, list):
        return None
    zones = _playable_zones(choices, phase)
    if not zones:
        return None
    return rng.choice(zones)


def _playable_zones(choices: list[dict[str, str]], phase: str) -> list[int]:
    zones: list[int] = []
    for item in choices:
        if not isinstance(item, dict):
            continue
        kind = item.get("kind")
        zone = item.get("zone")
        if isinstance(zone, bool) or not isinstance(zone, int):
            continue
        if phase == "guide" and kind == "guide":
            zones.append(zone)
        elif phase == "ask" and kind == "answer":
            zones.append(zone)
        elif phase == "error" and kind == "retry":
            zones.append(zone)
    return zones
