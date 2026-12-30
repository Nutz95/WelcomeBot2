"""One recorded MQTT publish, used by the metrics fake in tests."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MqttPublishRecord:
    """Topic, payload, and retain flag of one publish call."""

    topic: str
    payload: str
    retain: bool
