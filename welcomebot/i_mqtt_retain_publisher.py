"""Port that publishes a retained MQTT payload."""

from typing import Protocol


class IMqttRetainPublisher(Protocol):
    """Send one topic payload, optionally retained."""

    def start(self) -> None:
        """Open the broker connection."""
        ...

    def publish(self, topic: str, payload: str, *, retain: bool) -> None:
        """Publish UTF-8 JSON to the broker."""
        ...

    def close(self) -> None:
        """Disconnect from the broker."""
        ...
