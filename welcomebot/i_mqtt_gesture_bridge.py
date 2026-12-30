"""MQTT pose subscriber owned by the kiosk composition root."""

from typing import Protocol


class IMqttGestureBridge(Protocol):
    """Start and stop the pose MQTT loop."""

    def start(self) -> None:
        """Connect and begin receiving pose samples."""

    def stop(self) -> None:
        """Stop receiving pose samples."""
