"""Allowed WELCOMEBOT reasoning-effort names."""

SUPPORTED_EFFORTS = frozenset({"none", "minimal", "low", "medium", "high", "xhigh"})


def checked_effort(effort: str, label: str) -> str:
    """Return the effort name, or raise if the backend would reject it."""
    if effort not in SUPPORTED_EFFORTS:
        raise ValueError(f"{label} must be one of: {', '.join(sorted(SUPPORTED_EFFORTS))}")
    return effort
