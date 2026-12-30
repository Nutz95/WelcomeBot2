"""Stick-figure head center and radius shared by the camera overlays."""

from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect

WIRE_WIDTH = 5
HEAD_MIN = 12
HEAD_RATIO = 0.09
HEAD_SHOULDER_LIFT = 12
SHOULDER_LEFT = 5
SHOULDER_RIGHT = 6


def head_center(points: list[ScreenPoint | None]) -> ScreenPoint | None:
    """Return the nose, or a point above the shoulder midpoint."""
    if points and points[0] is not None:
        return points[0]
    left = _shoulder(points, SHOULDER_LEFT)
    right = _shoulder(points, SHOULDER_RIGHT)
    if left is None or right is None:
        return None
    return ScreenPoint((left.x + right.x) // 2, min(left.y, right.y) - HEAD_SHOULDER_LIFT)


def head_radius(rect: ScreenRect, points: list[ScreenPoint | None]) -> int:
    """Size the head circle from shoulder span, or from the preview slot."""
    left = _shoulder(points, SHOULDER_LEFT)
    right = _shoulder(points, SHOULDER_RIGHT)
    if left is not None and right is not None:
        span = abs(right.x - left.x)
        if span > 0:
            return max(HEAD_MIN, span // 3)
    return max(HEAD_MIN, int(min(rect.width, rect.height) * HEAD_RATIO))


def _shoulder(points: list[ScreenPoint | None], index: int) -> ScreenPoint | None:
    if index >= len(points):
        return None
    return points[index]
