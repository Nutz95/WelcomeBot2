"""Latest pose sample for the native kiosk and MQTT writer."""

from typing import Protocol

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.pose_mqtt_sample import PoseMqttSample


class IGestureStore(Protocol):
    """Read the current pose and replace it with a new sample."""

    def update(self, sample: PoseMqttSample) -> None:
        """Replace the stored pose with a new sample."""

    def latest(self) -> GestureSnapshot | None:
        """Return the current pose, or None when it is missing or stale."""
