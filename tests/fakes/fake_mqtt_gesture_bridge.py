"""In-memory MQTT gesture bridge for FastAPI state tests."""


class FakeMqttGestureBridge:
    """Record start and stop without opening a broker connection."""

    def __init__(self) -> None:
        self.started = False
        self.stopped = False

    def start(self) -> None:
        """Mark the fake as connected."""
        self.started = True
        self.stopped = False

    def stop(self) -> None:
        """Mark the fake as disconnected."""
        self.stopped = True
        self.started = False
