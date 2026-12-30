"""Async visitor dialogue the session pump can tick."""

from typing import Protocol

from welcomebot.session_snapshot import SessionSnapshot


class IKioskDialogue(Protocol):
    """Snapshot, choice, and idle-clock updates for one visit."""

    async def snapshot(self) -> SessionSnapshot:
        """Tick timeouts and return the current screen."""

    async def choose(self, zone: int) -> SessionSnapshot:
        """Apply a locked zone and return the current screen."""

    async def note_activity(self) -> None:
        """Reset the idle clock because an arm is in a valid zone."""
