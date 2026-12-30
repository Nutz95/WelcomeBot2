"""Gesture MQTT payloads decode once into a typed pose sample."""

from welcomebot.pose_mqtt_parser import PoseMqttParser


def test_pose_payload_keeps_landmarks_and_arm() -> None:
    sample = PoseMqttParser().parse(
        '{"kind":"pose","confidence":0.9,"frame_id":4,"ts_ms":10,'
        '"frame_width":320,"frame_height":224,"arm_visible":true,'
        '"arm_angle_deg":12.5,"landmarks":[{"x":1.0,"y":2.0}]}'
    )
    assert sample is not None
    assert sample.frame_id == 4
    assert sample.arm_visible is True
    assert sample.arm_angle_deg == 12.5
    assert sample.landmarks[0].x == 1.0


def test_bad_json_and_non_pose_payloads_are_dropped() -> None:
    parser = PoseMqttParser()
    assert parser.parse("{") is None
    assert parser.parse('{"kind":"tick"}') is None
    assert parser.parse('{"kind":"pose","confidence":"nope"}') is None
    assert parser.parse('{"kind":"pose","confidence":[]}') is None
    assert parser.parse('{"kind":"pose","confidence":{"n":1}}') is None


def test_malformed_landmark_rows_are_skipped() -> None:
    sample = PoseMqttParser().parse(
        '{"kind":"pose","confidence":1,"frame_id":1,"ts_ms":1,'
        '"frame_width":320,"frame_height":224,'
        '"landmarks":[{"x":1.0,"y":2.0,"z":3.0},{"x":"nope","y":2.0},{"y":2.0},"skip"]}'
    )
    assert sample is not None
    assert len(sample.landmarks) == 1
    assert sample.landmarks[0].z == 3.0
