"""Camera stream URL comes from WELCOMEBOT_CAM_BASE_URL."""

import pytest

from welcomebot.cam_stream_url import cam_stream_url


def test_cam_stream_url_uses_the_configured_host(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WELCOMEBOT_CAM_BASE_URL", "http://cam.example:8000")
    monkeypatch.setenv("WELCOMEBOT_CAM_MJPEG_PATH", "stream")
    assert cam_stream_url() == "http://cam.example:8000/stream"


def test_cam_stream_url_requires_the_camera_host(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("WELCOMEBOT_CAM_BASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="WELCOMEBOT_CAM_BASE_URL"):
        cam_stream_url()
