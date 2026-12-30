"""Decode one gesture MQTT payload into a typed pose sample."""

import json

from welcomebot.json_float import json_float
from welcomebot.json_value import JsonValue
from welcomebot.landmark_point import LandmarkPoint
from welcomebot.pose_mqtt_sample import PoseMqttSample


class PoseMqttParser:
    """Accept only pose messages; drop malformed JSON or numbers."""

    def parse(self, payload: str) -> PoseMqttSample | None:
        """Return a pose sample, or None when the payload is not usable."""
        try:
            parsed: JsonValue = json.loads(payload)
        except json.JSONDecodeError:
            return None
        if not isinstance(parsed, dict):
            return None
        kind = parsed.get("kind", "")
        if not isinstance(kind, str) or kind.strip() != "pose":
            return None
        confidence = json_float(parsed.get("confidence", 0.0))
        frame_id = self._as_int(parsed.get("frame_id", 0))
        ts_ms = self._as_int(parsed.get("ts_ms", 0))
        frame_width = self._as_int(parsed.get("frame_width", 0))
        frame_height = self._as_int(parsed.get("frame_height", 0))
        angle = json_float(parsed.get("arm_angle_deg", 0.0))
        if (
            confidence is None
            or frame_id is None
            or ts_ms is None
            or frame_width is None
            or frame_height is None
            or angle is None
        ):
            return None
        return PoseMqttSample(
            confidence=confidence,
            frame_id=frame_id,
            ts_ms=ts_ms,
            frame_width=frame_width,
            frame_height=frame_height,
            arm_visible=parsed.get("arm_visible") is True,
            arm_angle_deg=angle,
            landmarks=self._landmarks(parsed.get("landmarks")),
        )

    def _as_int(self, raw: JsonValue) -> int | None:
        value = json_float(raw)
        if value is None:
            return None
        return int(value)

    def _landmarks(self, raw: JsonValue) -> list[LandmarkPoint]:
        if not isinstance(raw, list):
            return []
        points: list[LandmarkPoint] = []
        for item in raw:
            point = self._point(item)
            if point is not None:
                points.append(point)
        return points

    def _point(self, item: JsonValue) -> LandmarkPoint | None:
        if not isinstance(item, dict):
            return None
        x = json_float(item.get("x"))
        y = json_float(item.get("y"))
        if x is None or y is None:
            return None
        z = json_float(item.get("z", 0.0))
        return LandmarkPoint(x=x, y=y, z=0.0 if z is None else z)
