"""MQTT broker target for the MaixCam1 gesture publisher."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

_USB_PI_HOST = "192.168.4.1"
_DEFAULT_PORT = 1883
_DEFAULT_TOPIC = "welcomebot/cam/gesture"
_ENV_FILE_NAME = "mqtt.env"


@dataclass(frozen=True)
class MqttBrokerSettings:
    """Broker host, port, and gesture topic used by the camera publisher."""

    host: str
    port: int
    topic: str


def load_mqtt_broker_settings(
    app_dir: str,
    environ: dict[str, str] | None = None,
) -> MqttBrokerSettings:
    """Resolve MQTT settings from process env, then mqtt.env, then USB default."""
    env_map = _environ_map(environ)
    file_values = _read_env_file(Path(app_dir) / _ENV_FILE_NAME)
    host = _first_non_empty(
        env_map.get("WELCOMEBOT_MQTT_HOST", ""),
        file_values.get("WELCOMEBOT_MQTT_HOST", ""),
        _USB_PI_HOST,
    )
    port_raw = _first_non_empty(
        env_map.get("WELCOMEBOT_MQTT_PORT", ""),
        file_values.get("WELCOMEBOT_MQTT_PORT", ""),
        str(_DEFAULT_PORT),
    )
    topic = _first_non_empty(
        env_map.get("WELCOMEBOT_MQTT_TOPIC_GESTURE", ""),
        file_values.get("WELCOMEBOT_MQTT_TOPIC_GESTURE", ""),
        _DEFAULT_TOPIC,
    )
    return MqttBrokerSettings(host=host, port=int(port_raw), topic=topic)


def _environ_map(environ: dict[str, str] | None) -> dict[str, str]:
    if environ is not None:
        return dict(environ)
    copied: dict[str, str] = {}
    for key, value in os.environ.items():
        copied[key] = value
    return copied


def _read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line == "" or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        name, value = line.split("=", 1)
        values[name.strip()] = value.strip().strip('"').strip("'")
    return values


def _first_non_empty(*candidates: str) -> str:
    for candidate in candidates:
        stripped = candidate.strip()
        if stripped != "":
            return stripped
    return ""
