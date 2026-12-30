"""paho MQTT adapter that forwards pose topic payloads."""

from collections.abc import Callable

import paho.mqtt.client as mqtt

from welcomebot.i_mqtt_payload import IMqttPayload


class PahoMqttPoseClient:
    """Connect asynchronously and deliver UTF-8 pose messages."""

    def __init__(self) -> None:
        self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self._topic = ""
        self._on_payload: Callable[[str], None] | None = None
        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message

    def start(
        self,
        host: str,
        port: int,
        topic: str,
        on_payload: Callable[[str], None],
    ) -> None:
        """Connect and start the network loop in a daemon thread."""
        self._topic = topic
        self._on_payload = on_payload
        self._client.connect_async(host, port, 60)
        self._client.loop_start()

    def stop(self) -> None:
        """Stop the network loop and disconnect."""
        self._client.loop_stop()
        self._client.disconnect()

    def _on_connect(
        self,
        client: mqtt.Client,
        _userdata: str | None,
        _flags: mqtt.ConnectFlags,
        _reason_code: mqtt.ReasonCode,
        _properties: mqtt.Properties | None = None,
    ) -> None:
        client.subscribe(self._topic)

    def _on_message(
        self,
        _client: mqtt.Client,
        _userdata: str | None,
        message: IMqttPayload,
    ) -> None:
        callback = self._on_payload
        if callback is None:
            return
        try:
            raw = message.payload.decode("utf-8")
        except UnicodeDecodeError:
            return
        callback(raw)
