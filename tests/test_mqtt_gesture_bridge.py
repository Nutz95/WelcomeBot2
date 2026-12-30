"""Gesture MQTT bridge drops bad payloads and stores a decoded pose."""

from tests.fakes.fake_gesture_store import FakeGestureStore
from tests.fakes.fake_mqtt_pose_client import FakeMqttPoseClient
from welcomebot.mqtt_gesture_bridge import MqttGestureBridge


def test_bridge_stores_a_pose_payload() -> None:
    store = FakeGestureStore()
    client = FakeMqttPoseClient()
    bridge = MqttGestureBridge(client, "127.0.0.1", 1883, "welcomebot/cam/gesture", store)
    bridge.start()
    client.emit(
        '{"kind":"pose","confidence":0.8,"frame_id":7,"ts_ms":11,'
        '"frame_width":320,"frame_height":224,"arm_visible":true,'
        '"arm_angle_deg":9.5,"landmarks":[{"x":2.0,"y":3.0}]}'
    )
    latest = store.latest()
    assert latest is not None
    assert latest.frame_id == 7
    assert latest.arm_angle_deg == 9.5
    bridge.stop()
    assert client.stopped is True


def test_bridge_drops_malformed_payloads() -> None:
    store = FakeGestureStore()
    client = FakeMqttPoseClient()
    bridge = MqttGestureBridge(client, "127.0.0.1", 1883, "welcomebot/cam/gesture", store)
    bridge.start()
    client.emit('{"kind":"pose","confidence":[]}')
    assert store.latest() is None
    bridge.stop()
