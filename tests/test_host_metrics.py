"""Host metrics JSON is published retained on the configured topic."""

import json

from tests.fakes.fake_host_metrics_probe import FakeHostMetricsProbe
from tests.fakes.fake_mqtt_retain_publisher import FakeMqttRetainPublisher
from welcomebot.host_metrics_publisher import HostMetricsPublisher
from welcomebot.portable_host_metrics_probe import PortableHostMetricsProbe


def test_publish_once_retains_the_probe_payload() -> None:
    probe = FakeHostMetricsProbe()
    client = FakeMqttRetainPublisher()
    publisher = HostMetricsPublisher(
        probe=probe,
        client=client,
        topic="welcomebot/host/metrics",
        period_ms=1000,
        mode="web",
    )
    publisher.start()
    assert client.started is True
    body = publisher.publish_once()
    payload = json.loads(body)
    assert probe.last_mode == "web"
    assert payload["cpu_percent"] == 12.5
    assert payload["gpu_mem_mb"] == 128.0
    assert payload["processes"][0]["name"] == "chromium"
    assert client.messages[0].topic == "welcomebot/host/metrics"
    assert client.messages[0].retain is True
    publisher.stop()
    assert client.closed is True


def test_portable_probe_marks_missing_sensors() -> None:
    sample = PortableHostMetricsProbe().sample("idle")
    assert sample.mode == "idle"
    assert sample.cpu_percent == -1.0
    assert sample.gpu_mem_mb == -1.0
    assert sample.processes == []
