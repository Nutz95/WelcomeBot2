"""MQTT client that delivers pose payloads to one callback."""

from collections.abc import Callable
from typing import Protocol


class IMqttPoseClient(Protocol):
    """Connect, subscribe, and forward UTF-8 pose payloads."""

    def start(
        self,
        host: str,
        port: int,
        topic: str,
        on_payload: Callable[[str], None],
    ) -> None:
        """Open the broker connection and begin receiving payloads."""

    def stop(self) -> None:
        """Stop receiving payloads and disconnect."""
