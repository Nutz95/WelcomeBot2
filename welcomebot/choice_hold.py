"""Dwell timer for a valid gauge zone, plus an idle reset."""

from welcomebot.choice_hold_step import ChoiceHoldStep


class ChoiceHold:
    """Lock a zone after hold_ms. Restart after idle_ms without an arm."""

    def __init__(self, hold_ms: int, idle_ms: int) -> None:
        self._hold_ms = max(1, hold_ms)
        self._idle_ms = max(1, idle_ms)
        self._active_zone = 0
        self._started_at = 0
        self._locked_zone = 0
        self._idle_since: int | None = None

    def reset(self) -> None:
        """Drop the current dwell and any locked choice."""
        self._active_zone = 0
        self._started_at = 0
        self._locked_zone = 0
        self._idle_since = None

    def note(self, zone: int, now_ms: int) -> ChoiceHoldStep:
        """Advance the dwell. Zone 0 means rest or a missing arm."""
        if zone <= 0:
            return self._note_idle(now_ms)
        return self._note_zone(zone, now_ms)

    def _note_idle(self, now_ms: int) -> ChoiceHoldStep:
        self._active_zone = 0
        self._started_at = 0
        if self._idle_since is None:
            self._idle_since = now_ms
        idle_for = now_ms - self._idle_since
        if idle_for >= self._idle_ms and self._locked_zone != 0:
            self._locked_zone = 0
            self._idle_since = now_ms
        return ChoiceHoldStep(0.0, 0, self._locked_zone, False)

    def _note_zone(self, zone: int, now_ms: int) -> ChoiceHoldStep:
        self._idle_since = None
        if zone != self._active_zone:
            self._active_zone = zone
            self._started_at = now_ms
            if self._locked_zone != 0 and self._locked_zone != zone:
                self._locked_zone = 0
        elapsed = now_ms - self._started_at
        progress = min(1.0, elapsed / self._hold_ms)
        just_locked = False
        if progress >= 1.0 and self._locked_zone != zone:
            self._locked_zone = zone
            just_locked = True
        shown = 1.0 if self._locked_zone == zone else progress
        return ChoiceHoldStep(shown, zone, self._locked_zone, just_locked)
