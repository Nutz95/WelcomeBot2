"""Background MQTT subscriber that fills the gesture store."""

from welcomebot.i_gesture_store import IGestureStore
from welcomebot.i_mqtt_pose_client import IMqttPoseClient
from welcomebot.pose_mqtt_parser import PoseMqttParser


class MqttGestureBridge:
    """Subscribe to the pose topic and push samples into the store."""

    def __init__(
        self,
        client: IMqttPoseClient,
        mqtt_host: str,
        mqtt_port: int,
        mqtt_topic: str,
        store: IGestureStore,
    ) -> None:
        self._client = client
        self._mqtt_host = mqtt_host
        self._mqtt_port = mqtt_port
        self._mqtt_topic = mqtt_topic
        self._store = store
        self._parser = PoseMqttParser()

    def start(self) -> None:
        """Connect and start receiving pose payloads."""
        self._client.start(
            self._mqtt_host,
            self._mqtt_port,
            self._mqtt_topic,
            self.handle_payload,
        )

    def stop(self) -> None:
        """Stop receiving pose payloads."""
        self._client.stop()

    def handle_payload(self, raw: str) -> None:
        """Decode one pose payload and store it when usable."""
        sample = self._parser.parse(raw)
        if sample is None:
            return
        self._store.update(sample)
