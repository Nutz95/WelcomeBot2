"""In-memory visitor dialogue for session pump tests."""

from welcomebot.session_snapshot import SessionSnapshot


class FakeKioskDialogue:
    """Return one snapshot and record choose/activity calls."""

    def __init__(self, snapshot: SessionSnapshot) -> None:
        self.snapshot_value = snapshot
        self.chosen: list[int] = []
        self.activity = 0

    async def snapshot(self) -> SessionSnapshot:
        """Return the published visit screen."""
        return self.snapshot_value

    async def choose(self, zone: int) -> SessionSnapshot:
        """Record a locked zone and return the same screen."""
        self.chosen.append(zone)
        return self.snapshot_value

    async def note_activity(self) -> None:
        """Count idle-clock resets."""
        self.activity += 1
