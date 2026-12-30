"""Controllable monotonic clock for store expiry tests."""


class FakeClock:
    """Advance time without sleeping."""

    def __init__(self, now: float = 0.0) -> None:
        self._now = now

    def monotonic(self) -> float:
        """Return the fake timestamp."""
        return self._now

    def advance(self, seconds: float) -> None:
        """Move the fake timestamp forward."""
        self._now += seconds
