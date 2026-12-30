"""In-memory session port for kiosk loop tests."""

from welcomebot.session_snapshot import SessionSnapshot


class FakeKioskSession:
    """Publish one snapshot and record choose/activity requests."""

    def __init__(self, snapshot: SessionSnapshot | None = None) -> None:
        self.snapshot = snapshot
        self.chosen: list[int] = []
        self.activity = 0

    def latest_snapshot(self) -> SessionSnapshot | None:
        """Return the published visit screen."""
        return self.snapshot

    def request_choose(self, zone: int) -> None:
        """Record a locked zone."""
        self.chosen.append(zone)

    def request_activity(self) -> None:
        """Count idle-clock resets."""
        self.activity += 1
