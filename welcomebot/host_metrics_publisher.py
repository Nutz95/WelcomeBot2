"""Background MQTT publisher for host metrics."""

import threading

from welcomebot.i_host_metrics_probe import IHostMetricsProbe
from welcomebot.i_mqtt_retain_publisher import IMqttRetainPublisher
from welcomebot.kiosk_event import kiosk_event


class HostMetricsPublisher:
    """Sample the host on an interval and retain the latest JSON."""

    def __init__(
        self,
        probe: IHostMetricsProbe,
        client: IMqttRetainPublisher,
        topic: str,
        period_ms: int,
        mode: str,
    ) -> None:
        self._probe = probe
        self._client = client
        self._topic = topic
        self._period_s = max(0.2, period_ms / 1000.0)
        self._mode = mode
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Start the daemon publish loop."""
        if self._thread is not None:
            return
        self._client.start()
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="host-metrics", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop publishing and close the MQTT client."""
        self._stop.set()
        thread = self._thread
        if thread is not None:
            thread.join(timeout=2.0)
        self._thread = None
        self._client.close()

    def publish_once(self) -> str:
        """Sample and publish one retained payload. Returns the JSON body."""
        payload = self._probe.sample(self._mode).to_json()
        self._client.publish(self._topic, payload, retain=True)
        return payload

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.publish_once()
            except (OSError, ValueError, TypeError) as error:
                kiosk_event(f"metrics publish deferred: {error}")
            self._stop.wait(self._period_s)
