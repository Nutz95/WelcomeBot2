"""Draw a stick-figure pose overlay on the camera preview."""

import pygame

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.pose_bones import BODY_BONES
from welcomebot.pose_head import WIRE_WIDTH, head_center, head_radius
from welcomebot.pose_point_mapper import PosePointMapper
from welcomebot import pygame_ink
from welcomebot.rgb_color import RgbColor
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect


class WireSkeletonPainter:
    """Paint thick body bones and one head circle when landmarks exist."""

    def __init__(self) -> None:
        self._mapper = PosePointMapper()

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
        color: RgbColor,
    ) -> None:
        """Draw a stick figure inside the fitted video rect."""
        points = self._points(rect, pose)
        if not points:
            return
        for bone in BODY_BONES:
            start = points[bone.start] if bone.start < len(points) else None
            end = points[bone.end] if bone.end < len(points) else None
            if start is None or end is None:
                continue
            pygame_ink.line(surface, start, end, color, WIRE_WIDTH)
        head = head_center(points)
        if head is not None:
            pygame_ink.circle(surface, head, head_radius(rect, points), color, WIRE_WIDTH)

    def _points(
        self,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
    ) -> list[ScreenPoint | None]:
        if pose is None or pose.kind != "pose" or not pose.landmarks:
            return []
        return self._mapper.map(rect, pose)
