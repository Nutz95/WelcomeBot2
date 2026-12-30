"""Draw thin COCO pose bones on the camera preview."""

import pygame

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.pose_bones import WIRE_BONES
from welcomebot.pose_point_mapper import PosePointMapper
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect


class WireSkeletonPainter:
    """Paint a wire overlay, or nothing when the pose has no landmarks."""

    def __init__(self) -> None:
        self._mapper = PosePointMapper()

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
        color: tuple[int, int, int],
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
            pygame.draw.line(surface, color, (start.x, start.y), (end.x, end.y), 2)
        for point in points:
            if point is None:
                continue
            pygame.draw.circle(surface, color, (point.x, point.y), 3)

    def _points(
        self,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
    ) -> list[ScreenPoint | None]:
        if pose is None or pose.kind != "pose" or not pose.landmarks:
            return []
        return self._mapper.map(rect, pose)
