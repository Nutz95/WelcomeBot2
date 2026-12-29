"""Keep a stand briefing inside an optional character budget."""


def clip_briefing(briefing: str, max_chars: int) -> str:
    """Return the briefing unchanged when max_chars is 0, otherwise trim it."""
    if max_chars <= 0:
        return briefing
    clipped = briefing.strip()
    if len(clipped) <= max_chars:
        return clipped
    return clipped[:max_chars].rstrip() + "."
