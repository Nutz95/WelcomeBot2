"""Standing rest pose as fractions of the preview slot."""

from dataclasses import dataclass

from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect

_HEAD_Y = 0.22
_SHOULDER_Y = 0.34
_ELBOW_Y = 0.50
_HAND_Y = 0.66
_HIP_Y = 0.58
_KNEE_Y = 0.76
_FOOT_Y = 0.92
_SHOULDER_SIDE = 0.16
_ELBOW_SIDE = 0.24
_HAND_SIDE = 0.20
_HIP_SIDE = 0.10
_LEG_SIDE = 0.12
LANDMARK_COUNT = 17


@dataclass(frozen=True)
class RestJoint:
    """One COCO joint as a horizontal side and a vertical fraction."""

    index: int
    side: float
    height: float


_REST_JOINTS = [
    RestJoint(0, 0.0, _HEAD_Y),
    RestJoint(5, -_SHOULDER_SIDE, _SHOULDER_Y),
    RestJoint(6, _SHOULDER_SIDE, _SHOULDER_Y),
    RestJoint(7, -_ELBOW_SIDE, _ELBOW_Y),
    RestJoint(8, _ELBOW_SIDE, _ELBOW_Y),
    RestJoint(9, -_HAND_SIDE, _HAND_Y),
    RestJoint(10, _HAND_SIDE, _HAND_Y),
    RestJoint(11, -_HIP_SIDE, _HIP_Y),
    RestJoint(12, _HIP_SIDE, _HIP_Y),
    RestJoint(13, -_LEG_SIDE, _KNEE_Y),
    RestJoint(14, _LEG_SIDE, _KNEE_Y),
    RestJoint(15, -_LEG_SIDE, _FOOT_Y),
    RestJoint(16, _LEG_SIDE, _FOOT_Y),
]


def rest_silhouette(rect: ScreenRect) -> list[ScreenPoint | None]:
    """Place a standing figure inside the preview rectangle."""
    cx = rect.x + rect.width // 2
    points: list[ScreenPoint | None] = [None] * LANDMARK_COUNT
    for joint in _REST_JOINTS:
        points[joint.index] = ScreenPoint(
            cx + int(rect.width * joint.side),
            rect.y + int(rect.height * joint.height),
        )
    return points
