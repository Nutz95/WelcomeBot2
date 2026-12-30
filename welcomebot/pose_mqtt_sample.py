"""One typed pose sample decoded from the gesture MQTT payload."""

from dataclasses import dataclass, field

from welcomebot.landmark_point import LandmarkPoint


@dataclass(frozen=True)
class PoseMqttSample:
    """Pose fields the host stores after a successful MQTT decode."""

    confidence: float
    frame_id: int
    ts_ms: int
    frame_width: int
    frame_height: int
    arm_visible: bool
    arm_angle_deg: float
    landmarks: list[LandmarkPoint] = field(default_factory=list)

    def __post_init__(self) -> None:
        object.__setattr__(self, "landmarks", list(self.landmarks))
