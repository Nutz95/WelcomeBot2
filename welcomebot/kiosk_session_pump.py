"""Background ticker that publishes the latest visitor snapshot."""

import asyncio
import threading

from welcomebot.i_kiosk_dialogue import IKioskDialogue
from welcomebot.session_snapshot import SessionSnapshot

_TICK_SEC = 0.05


class KioskSessionPump:
    """Expose the latest session snapshot to the pygame thread."""

    def __init__(self, dialogue: IKioskDialogue) -> None:
        self._dialogue = dialogue
        self._lock = threading.Lock()
        self._snapshot: SessionSnapshot | None = None
        self._choose_zone = 0
        self._activity = False
        self._stop = threading.Event()

    def stop(self) -> None:
        """Stop the snapshot ticker."""
        self._stop.set()

    def latest_snapshot(self) -> SessionSnapshot | None:
        """Return the last published screen, if boot has produced one."""
        with self._lock:
            return self._snapshot

    def request_choose(self, zone: int) -> None:
        """Queue a locked zone for the session thread."""
        if zone <= 0:
            return
        with self._lock:
            self._choose_zone = zone

    def request_activity(self) -> None:
        """Queue an idle-clock reset while the arm stays in a zone."""
        with self._lock:
            self._activity = True

    async def serve(self) -> None:
        """Tick the dialogue until stop is requested."""
        while not self._stop.is_set():
            await self._tick()
            await asyncio.sleep(_TICK_SEC)

    async def _tick(self) -> None:
        zone = 0
        activity = False
        with self._lock:
            zone = self._choose_zone
            self._choose_zone = 0
            activity = self._activity
            self._activity = False
        if activity:
            await self._dialogue.note_activity()
        if zone > 0:
            snapshot = await self._dialogue.choose(zone)
        else:
            snapshot = await self._dialogue.snapshot()
        with self._lock:
            self._snapshot = snapshot
