"""MQTT payload bytes delivered to the pose subscriber."""

from typing import Protocol


class IMqttPayload(Protocol):
    """One broker message body."""

    payload: bytes
