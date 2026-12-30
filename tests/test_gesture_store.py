"""Gesture store keeps a fresh pose and drops a stale one."""

from tests.fakes.fake_clock import FakeClock
from welcomebot.gesture_store import GestureStore
from welcomebot.pose_mqtt_sample import PoseMqttSample


def _sample() -> PoseMqttSample:
    return PoseMqttSample(
        confidence=1.0,
        frame_id=3,
        ts_ms=10,
        frame_width=320,
        frame_height=224,
        arm_visible=True,
        arm_angle_deg=12.0,
        landmarks=[],
    )


def test_fresh_pose_is_returned() -> None:
    clock = FakeClock(10.0)
    store = GestureStore(clock)
    store.update(_sample())
    latest = store.latest()
    assert latest is not None
    assert latest.frame_id == 3


def test_pose_expires_after_the_stale_window() -> None:
    clock = FakeClock(10.0)
    store = GestureStore(clock)
    store.update(_sample())
    clock.advance(1.6)
    assert store.latest() is None
