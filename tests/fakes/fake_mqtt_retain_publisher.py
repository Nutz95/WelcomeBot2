"""In-memory MQTT publisher for metrics tests."""

from welcomebot.mqtt_publish_record import MqttPublishRecord


class FakeMqttRetainPublisher:
    """Record published topics and payloads."""

    def __init__(self) -> None:
        self.messages: list[MqttPublishRecord] = []
        self.started = False
        self.closed = False

    def start(self) -> None:
        """Mark the fake as connected."""
        self.started = True

    def publish(self, topic: str, payload: str, *, retain: bool) -> None:
        """Store one publish call."""
        self.messages.append(MqttPublishRecord(topic=topic, payload=payload, retain=retain))

    def close(self) -> None:
        """Mark the fake as closed."""
        self.closed = True
