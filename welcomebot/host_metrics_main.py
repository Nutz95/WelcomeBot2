"""Publish host metrics on MQTT without starting the visitor UI."""

import time

from welcomebot.app_settings import AppSettings
from welcomebot.open_host_metrics_publisher import open_host_metrics_publisher


def main() -> None:
    """Run the metrics publisher until interrupted."""
    settings = AppSettings.from_env()
    publisher = open_host_metrics_publisher(settings, "idle")
    publisher.start()
    print(
        f"metrics mqtt {settings.mqtt_host}:{settings.mqtt_port} "
        f"topic={settings.mqtt_topic_metrics}",
        flush=True,
    )
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        publisher.stop()


if __name__ == "__main__":
    main()
