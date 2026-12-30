"""paho MQTT adapter that publishes retained JSON."""

import paho.mqtt.client as mqtt


class PahoRetainPublisher:
    """Connect asynchronously and publish retained metrics."""

    def __init__(self, host: str, port: int) -> None:
        self._host = host
        self._port = port
        self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    def start(self) -> None:
        """Connect and start the network loop."""
        self._client.connect_async(self._host, self._port, 60)
        self._client.loop_start()

    def publish(self, topic: str, payload: str, *, retain: bool) -> None:
        """Publish one payload. Broker blips are ignored until the next tick."""
        self._client.publish(topic, payload, qos=0, retain=retain)

    def close(self) -> None:
        """Stop the network loop and disconnect."""
        self._client.loop_stop()
        self._client.disconnect()
