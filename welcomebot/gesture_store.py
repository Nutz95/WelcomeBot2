"""Thread-safe holder for the latest MQTT pose sample."""

import threading

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.i_clock import IClock
from welcomebot.pose_mqtt_sample import PoseMqttSample

_STALE_SEC = 1.5


class GestureStore:
    """Remember the most recent pose / landmarks for the native kiosk and web UI."""

    def __init__(self, clock: IClock) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        self._latest: GestureSnapshot | None = None

    def update(self, sample: PoseMqttSample) -> None:
        """Replace the stored pose with a new sample."""
        snapshot = GestureSnapshot(
            kind="pose",
            confidence=sample.confidence,
            updated_at_monotonic=self._clock.monotonic(),
            frame_id=sample.frame_id,
            ts_ms=sample.ts_ms,
            frame_width=sample.frame_width,
            frame_height=sample.frame_height,
            arm_visible=sample.arm_visible,
            arm_angle_deg=sample.arm_angle_deg,
            landmarks=sample.landmarks,
        )
        with self._lock:
            self._latest = snapshot

    def latest(self) -> GestureSnapshot | None:
        """Return the current pose, or None when it is missing or stale."""
        with self._lock:
            latest = self._latest
        if latest is None:
            return None
        if self._clock.monotonic() - latest.updated_at_monotonic > _STALE_SEC:
            return None
        return latest
