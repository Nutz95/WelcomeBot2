"""FastAPI routes read one typed WelcomeAppState object."""

import pytest
from fastapi import FastAPI, Request

from tests.fakes.fake_gesture_store import FakeGestureStore
from tests.fakes.fake_host_metrics_probe import FakeHostMetricsProbe
from tests.fakes.fake_kiosk_dialogue import FakeKioskDialogue
from tests.fakes.fake_mqtt_gesture_bridge import FakeMqttGestureBridge
from tests.fakes.fake_mqtt_retain_publisher import FakeMqttRetainPublisher
from tests.fakes.fake_session_snapshot import fake_guide_snapshot
from welcomebot.app_settings import AppSettings
from welcomebot.flow_loader import load_flow
from welcomebot.host_metrics_publisher import HostMetricsPublisher
from welcomebot.repo_paths import config_path
from welcomebot.welcome_app_state import WelcomeAppState
from welcomebot.welcome_state import welcome_state


def test_welcome_state_returns_the_wired_object() -> None:
    state = _wired_state()
    app = FastAPI()
    app.state.welcome = state
    assert welcome_state(_request(app)) is state


def test_welcome_state_fails_when_the_app_is_not_wired() -> None:
    app = FastAPI()
    app.state.welcome = "missing"
    with pytest.raises(RuntimeError, match="not wired"):
        welcome_state(_request(app))


def _wired_state() -> WelcomeAppState:
    return WelcomeAppState(
        settings=_settings(),
        gesture_store=FakeGestureStore(),
        mqtt_bridge=FakeMqttGestureBridge(),
        metrics=HostMetricsPublisher(
            probe=FakeHostMetricsProbe(),
            client=FakeMqttRetainPublisher(),
            topic="welcomebot/host/metrics",
            period_ms=1000,
            mode="web",
        ),
        kiosk=FakeKioskDialogue(fake_guide_snapshot()),
        flow=load_flow(config_path("flow.yaml")),
        cam_stream_url="http://cam.example:8000/stream",
        stand_count=4,
        persona_count=3,
    )


def _settings() -> AppSettings:
    return AppSettings(
        mqtt_host="127.0.0.1",
        mqtt_port=1883,
        mqtt_topic_gesture="welcomebot/cam/gesture",
        mqtt_topic_metrics="welcomebot/host/metrics",
        metrics_period_ms=1000,
        display_orientation="landscape",
        choice_hold_sec=5.0,
        choice_idle_sec=5.0,
        ui_profile="desktop",
        ui_poll_ms=200,
        kiosk_fullscreen=False,
    )


def _request(app: FastAPI) -> Request:
    return Request(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/",
            "raw_path": b"/",
            "query_string": b"",
            "headers": [],
            "client": ("test", 123),
            "server": ("test", 80),
            "app": app,
        }
    )
