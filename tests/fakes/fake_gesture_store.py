"""In-memory pose store for kiosk loop tests."""

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.pose_mqtt_sample import PoseMqttSample


class FakeGestureStore:
    """Hold one pose sample without MQTT."""

    def __init__(self, pose: GestureSnapshot | None = None) -> None:
        self._latest = pose

    def update(self, sample: PoseMqttSample) -> None:
        """Replace the stored pose."""
        self._latest = GestureSnapshot(
            kind="pose",
            confidence=sample.confidence,
            updated_at_monotonic=0.0,
            frame_id=sample.frame_id,
            ts_ms=sample.ts_ms,
            frame_width=sample.frame_width,
            frame_height=sample.frame_height,
            arm_visible=sample.arm_visible,
            arm_angle_deg=sample.arm_angle_deg,
            landmarks=sample.landmarks,
        )

    def latest(self) -> GestureSnapshot | None:
        """Return the current pose."""
        return self._latest
