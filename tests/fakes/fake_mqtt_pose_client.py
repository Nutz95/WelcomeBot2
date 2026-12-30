"""In-memory MQTT pose client for gesture bridge tests."""

from collections.abc import Callable


class FakeMqttPoseClient:
    """Record start/stop and deliver payloads through the registered callback."""

    def __init__(self) -> None:
        self.started = False
        self.stopped = False
        self.host = ""
        self.port = 0
        self.topic = ""
        self._on_payload: Callable[[str], None] | None = None

    def start(
        self,
        host: str,
        port: int,
        topic: str,
        on_payload: Callable[[str], None],
    ) -> None:
        """Remember the subscription and mark the fake as connected."""
        self.started = True
        self.stopped = False
        self.host = host
        self.port = port
        self.topic = topic
        self._on_payload = on_payload

    def stop(self) -> None:
        """Mark the fake as disconnected."""
        self.stopped = True
        self.started = False

    def emit(self, raw: str) -> None:
        """Deliver one UTF-8 payload to the bridge."""
        callback = self._on_payload
        if callback is None:
            raise RuntimeError("fake MQTT client is not started")
        callback(raw)
