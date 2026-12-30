"""Draw thin COCO pose bones on the camera preview."""

import pygame

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.pose_bones import WIRE_BONES
from welcomebot.pose_point_mapper import PosePointMapper
from welcomebot import pygame_ink
from welcomebot.rgb_color import RgbColor
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect

_WIRE_WIDTH = 2
_JOINT_RADIUS = 3


class WireSkeletonPainter:
    """Paint a wire overlay, or nothing when the pose has no landmarks."""

    def __init__(self) -> None:
        self._mapper = PosePointMapper()

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
        color: RgbColor,
    ) -> None:
        """Draw thin bones and joints inside the fitted video rect."""
        points = self._points(rect, pose)
        if not points:
            return
        for bone in WIRE_BONES:
            start = points[bone.start] if bone.start < len(points) else None
            end = points[bone.end] if bone.end < len(points) else None
            if start is None or end is None:
                continue
            pygame_ink.line(surface, start, end, color, _WIRE_WIDTH)
        for point in points:
            if point is None:
                continue
            pygame_ink.circle(surface, point, _JOINT_RADIUS, color)

    def _points(
        self,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
    ) -> list[ScreenPoint | None]:
        if pose is None or pose.kind != "pose" or not pose.landmarks:
            return []
        return self._mapper.map(rect, pose)
