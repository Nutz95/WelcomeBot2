"""Composition helper that wires the metrics probe to the Pi broker."""

from welcomebot.app_settings import AppSettings
from welcomebot.host_metrics_publisher import HostMetricsPublisher
from welcomebot.open_host_metrics_probe import open_host_metrics_probe
from welcomebot.paho_retain_publisher import PahoRetainPublisher


def open_host_metrics_publisher(settings: AppSettings, mode: str) -> HostMetricsPublisher:
    """Build a publisher for web, kiosk, or idle metrics."""
    client = PahoRetainPublisher(settings.mqtt_host, settings.mqtt_port)
    return HostMetricsPublisher(
        probe=open_host_metrics_probe(),
        client=client,
        topic=settings.mqtt_topic_metrics,
        period_ms=settings.metrics_period_ms,
        mode=mode,
    )
