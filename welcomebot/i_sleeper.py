"""Pause the current thread without owning `time.sleep`."""

from typing import Protocol


class ISleeper(Protocol):
    """Sleep for a reconnect or poll interval."""

    def sleep(self, seconds: float) -> None:
        """Block for `seconds`."""
