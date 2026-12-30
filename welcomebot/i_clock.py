"""Monotonic clock used by stores that expire samples."""

from typing import Protocol


class IClock(Protocol):
    """Read a monotonic timestamp in seconds."""

    def monotonic(self) -> float:
        """Return seconds from an arbitrary origin."""
