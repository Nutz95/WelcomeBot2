"""Draw the left-facing choice gauge and its needle."""

import math

import pygame

from welcomebot.choice_geometry import (
    HORIZON_LIMIT_DEG,
    VALID_HALF_DEG,
    sector_edges,
)
from welcomebot.display_palette import DOCK, GAUGE_HUB, GAUGE_RIM, NEEDLE, REST, WHITE, ZONE_COLORS
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot import pygame_ink
from welcomebot.rgb_color import RgbColor
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect

_DOCK_RADIUS = 8
_PIVOT_RATIO = 0.86
_RADIUS_INSET = 8
_RADIUS_MIN = 24
_HUB_RADIUS = 10
_NEEDLE_ALONG = 12
_NEEDLE_SIDE = 10
_LABEL_LIFT = 28
_RIM_STEP_DEG = 6
_ACTIVE_RIM_WIDTH = 4
_HUB_STROKE = 2


class GaugePainter:
    """Paint rest caps, zone wedges, and the live arm needle."""

    def __init__(self, fonts: KioskFonts) -> None:
        self._fonts = fonts

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        count: int,
        angle_deg: float,
        active_zone: int,
    ) -> None:
        """Fill the dock gauge for the current chip count."""
        pygame_ink.fill_rect(surface, rect, DOCK, _DOCK_RADIUS)
        if count < 2:
            return
        pivot_x = rect.x + int(rect.width * _PIVOT_RATIO)
        pivot_y = rect.y + rect.height // 2
        radius = max(_RADIUS_MIN, min(rect.width, rect.height) // 2 - _RADIUS_INSET)
        self._wedge(surface, pivot_x, pivot_y, radius, -HORIZON_LIMIT_DEG, -VALID_HALF_DEG, REST)
        self._wedge(surface, pivot_x, pivot_y, radius, VALID_HALF_DEG, HORIZON_LIMIT_DEG, REST)
        for zone in range(1, count + 1):
            edges = sector_edges(zone, count)
            color = ZONE_COLORS.get(zone, REST)
            self._wedge(surface, pivot_x, pivot_y, radius, edges.end, edges.start, color)
            if zone == active_zone:
                pygame_ink.polygon(
                    surface,
                    self._rim(pivot_x, pivot_y, radius, edges.end, edges.start),
                    WHITE,
                    _ACTIVE_RIM_WIDTH,
                )
        self._needle(surface, pivot_x, pivot_y, radius, angle_deg)
        hub = ScreenPoint(pivot_x, pivot_y)
        pygame_ink.circle(surface, hub, _HUB_RADIUS, GAUGE_HUB)
        pygame_ink.circle(surface, hub, _HUB_RADIUS, NEEDLE, _HUB_STROKE)
        if active_zone > 0:
            text = pygame_ink.render(self._fonts.chip, str(active_zone), WHITE)
            pygame_ink.blit(
                surface,
                text,
                ScreenPoint(pivot_x - text.get_width() // 2, pivot_y - _LABEL_LIFT),
            )

    def _wedge(
        self,
        surface: pygame.Surface,
        cx: int,
        cy: int,
        radius: int,
        from_deg: float,
        to_deg: float,
        color: RgbColor,
    ) -> None:
        points = self._rim(cx, cy, radius, from_deg, to_deg)
        pygame_ink.polygon(surface, points, color)
        pygame_ink.polygon(surface, points, GAUGE_RIM, _HUB_STROKE)

    def _rim(
        self,
        cx: int,
        cy: int,
        radius: int,
        from_deg: float,
        to_deg: float,
    ) -> list[ScreenPoint]:
        steps = max(2, int(abs(to_deg - from_deg) / _RIM_STEP_DEG))
        points = [ScreenPoint(cx, cy)]
        for step in range(steps + 1):
            deg = from_deg + ((to_deg - from_deg) * step) / steps
            points.append(self._point(cx, cy, radius, deg))
        return points

    def _needle(
        self,
        surface: pygame.Surface,
        cx: int,
        cy: int,
        radius: int,
        angle_deg: float,
    ) -> None:
        tip = self._point(cx, cy, int(radius * _PIVOT_RATIO), angle_deg)
        left = self._offset(cx, cy, angle_deg, _NEEDLE_ALONG, _NEEDLE_SIDE)
        right = self._offset(cx, cy, angle_deg, _NEEDLE_ALONG, -_NEEDLE_SIDE)
        pygame_ink.polygon(surface, [tip, left, right], NEEDLE)

    def _point(self, cx: int, cy: int, radius: int, angle_deg: float) -> ScreenPoint:
        rad = math.radians(angle_deg)
        return ScreenPoint(cx - int(radius * math.cos(rad)), cy - int(radius * math.sin(rad)))

    def _offset(
        self,
        cx: int,
        cy: int,
        angle_deg: float,
        along: int,
        side: int,
    ) -> ScreenPoint:
        base = self._point(cx, cy, along, angle_deg)
        rad = math.radians(angle_deg + 90)
        return ScreenPoint(
            base.x - int(side * math.cos(rad)),
            base.y - int(side * math.sin(rad)),
        )
