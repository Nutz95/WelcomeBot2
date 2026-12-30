"""Host settings load without requiring the camera MJPEG URL."""

import pytest

from welcomebot.app_settings import AppSettings


def test_settings_load_without_a_camera_host(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("WELCOMEBOT_CAM_BASE_URL", raising=False)
    settings = AppSettings.from_env()
    assert settings.mqtt_host != ""
    assert settings.mqtt_topic_metrics != ""
