"""Session view the native paint loop can poll and drive."""

from typing import Protocol

from welcomebot.session_snapshot import SessionSnapshot


class IKioskSession(Protocol):
    """Latest visit snapshot plus the two visitor actions."""

    def latest_snapshot(self) -> SessionSnapshot | None:
        """Return the last published screen, if boot has produced one."""

    def request_choose(self, zone: int) -> None:
        """Queue a locked zone for the session thread."""

    def request_activity(self) -> None:
        """Queue an idle-clock reset while the arm stays in a zone."""
