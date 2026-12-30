"""Draw the COCO pose as a filled person on the dock."""

import pygame

from welcomebot.display_palette import SILHOUETTE_SHADOW
from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.pose_bones import BODY_BONES
from welcomebot.pose_point_mapper import PosePointMapper
from welcomebot import pygame_ink
from welcomebot.rgb_color import RgbColor
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect
from welcomebot.silhouette_rest import LANDMARK_COUNT, rest_silhouette

_BODY_WIDTH = 12
_MIN_WIDTH = 8
_SHADOW_EXTRA = 8
_HEAD_MIN = 16
_HEAD_EXTRA = 8


class SilhouettePainter:
    """Paint a standing figure, or the live pose when landmarks exist."""

    def __init__(self) -> None:
        self._mapper = PosePointMapper()

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
        color: RgbColor,
    ) -> None:
        """Draw the current pose bones inside the given slot."""
        points = self._points(rect, pose)
        self._figure(surface, points, SILHOUETTE_SHADOW, _SHADOW_EXTRA)
        self._figure(surface, points, color, 0)

    def _points(
        self,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
    ) -> list[ScreenPoint | None]:
        if pose is None or pose.kind != "pose" or not pose.landmarks:
            return rest_silhouette(rect)
        mapped = self._mapper.map(rect, pose)
        while len(mapped) < LANDMARK_COUNT:
            mapped.append(None)
        return mapped

    def _figure(
        self,
        surface: pygame.Surface,
        points: list[ScreenPoint | None],
        color: RgbColor,
        extra: int,
    ) -> None:
        width = max(_MIN_WIDTH, extra + _BODY_WIDTH)
        for bone in BODY_BONES:
            start = points[bone.start] if bone.start < len(points) else None
            end = points[bone.end] if bone.end < len(points) else None
            if start is None or end is None:
                continue
            pygame_ink.line(surface, start, end, color, width)
        head = points[0] if points else None
        if head is not None:
            pygame_ink.circle(
                surface,
                head,
                max(_HEAD_MIN, width + _HEAD_EXTRA),
                color,
            )
