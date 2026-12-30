"""Sleeper that records delays without waiting."""


class FakeImmediateSleeper:
    """Count sleep calls and return at once."""

    def __init__(self) -> None:
        self.seconds: list[float] = []

    def sleep(self, seconds: float) -> None:
        """Remember the delay and continue."""
        self.seconds.append(seconds)
