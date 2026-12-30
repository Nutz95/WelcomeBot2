"""Camera MQTT settings prefer env, then mqtt.env, then the USB default."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "maixcam" / "cam1_gesture"))

from mqtt_broker_settings import load_mqtt_broker_settings


def test_mqtt_env_file_sets_wifi_broker(tmp_path: Path) -> None:
    (tmp_path / "mqtt.env").write_text(
        "WELCOMEBOT_MQTT_HOST=10.0.0.8\nWELCOMEBOT_MQTT_PORT=1883\n",
        encoding="utf-8",
    )
    settings = load_mqtt_broker_settings(str(tmp_path), environ={})
    assert settings.host == "10.0.0.8"
    assert settings.port == 1883
    assert settings.topic == "welcomebot/cam/gesture"


def test_process_env_overrides_mqtt_env_file(tmp_path: Path) -> None:
    (tmp_path / "mqtt.env").write_text(
        "WELCOMEBOT_MQTT_HOST=10.0.0.8\n",
        encoding="utf-8",
    )
    settings = load_mqtt_broker_settings(
        str(tmp_path),
        environ={"WELCOMEBOT_MQTT_HOST": "10.0.0.9"},
    )
    assert settings.host == "10.0.0.9"


def test_usb_default_when_no_env_and_no_file(tmp_path: Path) -> None:
    settings = load_mqtt_broker_settings(str(tmp_path), environ={})
    assert settings.host == "192.168.4.1"
