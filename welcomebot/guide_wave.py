"""Shared sine helper for looping badge motions."""

import math


def guide_wave(phase: float, wave_hz: float) -> float:
    """Return the looping wave used by the badge motions."""
    return math.sin(phase * wave_hz)
