"""Draw the COCO pose as a filled person on the dock."""

import pygame

from welcomebot.display_palette import SILHOUETTE_SHADOW
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.pose_bones import BODY_BONES
from welcomebot.pose_point_mapper import PosePointMapper
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect


class SilhouettePainter:
    """Paint a standing figure, or the live pose when landmarks exist."""

    def __init__(self) -> None:
        self._mapper = PosePointMapper()

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
        color: tuple[int, int, int],
    ) -> None:
        """Draw the current pose bones inside the given slot."""
        points = self._points(rect, pose)
        self._figure(surface, points, SILHOUETTE_SHADOW, 8)
        self._figure(surface, points, color, 0)

    def _points(
        self,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
    ) -> list[ScreenPoint | None]:
        if pose is None or pose.kind != "pose" or not pose.landmarks:
            return self._rest(rect)
        mapped = self._mapper.map(rect, pose)
        while len(mapped) < 17:
            mapped.append(None)
        return mapped

    def _rest(self, rect: ScreenRect) -> list[ScreenPoint | None]:
        cx = rect.x + rect.width // 2
        points: list[ScreenPoint | None] = [None] * 17
        points[0] = ScreenPoint(cx, self._frac_y(rect, 0.22))
        points[5] = ScreenPoint(self._side_x(rect, cx, -0.16), self._frac_y(rect, 0.34))
        points[6] = ScreenPoint(self._side_x(rect, cx, 0.16), self._frac_y(rect, 0.34))
        points[7] = ScreenPoint(self._side_x(rect, cx, -0.24), self._frac_y(rect, 0.5))
        points[8] = ScreenPoint(self._side_x(rect, cx, 0.24), self._frac_y(rect, 0.5))
        points[9] = ScreenPoint(self._side_x(rect, cx, -0.2), self._frac_y(rect, 0.66))
        points[10] = ScreenPoint(self._side_x(rect, cx, 0.2), self._frac_y(rect, 0.66))
        points[11] = ScreenPoint(self._side_x(rect, cx, -0.1), self._frac_y(rect, 0.58))
        points[12] = ScreenPoint(self._side_x(rect, cx, 0.1), self._frac_y(rect, 0.58))
        points[13] = ScreenPoint(self._side_x(rect, cx, -0.12), self._frac_y(rect, 0.76))
        points[14] = ScreenPoint(self._side_x(rect, cx, 0.12), self._frac_y(rect, 0.76))
        points[15] = ScreenPoint(self._side_x(rect, cx, -0.12), self._frac_y(rect, 0.92))
        points[16] = ScreenPoint(self._side_x(rect, cx, 0.12), self._frac_y(rect, 0.92))
        return points

    def _frac_y(self, rect: ScreenRect, fraction: float) -> int:
        return rect.y + int(rect.height * fraction)

    def _side_x(self, rect: ScreenRect, cx: int, side: float) -> int:
        return cx + int(rect.width * side)

    def _figure(
        self,
        surface: pygame.Surface,
        points: list[ScreenPoint | None],
        color: tuple[int, int, int],
        extra: int,
    ) -> None:
        width = max(6, extra + 10)
        for bone in BODY_BONES:
            start = points[bone.start] if bone.start < len(points) else None
            end = points[bone.end] if bone.end < len(points) else None
            if start is None or end is None:
                continue
            pygame.draw.line(surface, color, (start.x, start.y), (end.x, end.y), width)
        head = points[0] if points else None
        if head is not None:
            pygame.draw.circle(surface, color, (head.x, head.y), max(10, width + 4))
