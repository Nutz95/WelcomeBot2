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
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect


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
        pygame.draw.rect(
            surface,
            DOCK,
            (rect.x, rect.y, rect.width, rect.height),
            border_radius=8,
        )
        if count < 2:
            return
        pivot_x = rect.x + int(rect.width * 0.86)
        pivot_y = rect.y + rect.height // 2
        radius = max(24, min(rect.width, rect.height) // 2 - 8)
        self._wedge(surface, pivot_x, pivot_y, radius, -HORIZON_LIMIT_DEG, -VALID_HALF_DEG, REST)
        self._wedge(surface, pivot_x, pivot_y, radius, VALID_HALF_DEG, HORIZON_LIMIT_DEG, REST)
        for zone in range(1, count + 1):
            edges = sector_edges(zone, count)
            color = ZONE_COLORS.get(zone, REST)
            self._wedge(surface, pivot_x, pivot_y, radius, edges.end, edges.start, color)
            if zone == active_zone:
                pygame.draw.polygon(
                    surface,
                    WHITE,
                    self._xy(self._rim(pivot_x, pivot_y, radius, edges.end, edges.start)),
                    4,
                )
        self._needle(surface, pivot_x, pivot_y, radius, angle_deg)
        pygame.draw.circle(surface, GAUGE_HUB, (pivot_x, pivot_y), 10)
        pygame.draw.circle(surface, NEEDLE, (pivot_x, pivot_y), 10, 2)
        if active_zone > 0:
            label = str(active_zone)
            text = self._fonts.chip.render(label, True, WHITE)
            surface.blit(text, (pivot_x - text.get_width() // 2, pivot_y - 28))

    def _wedge(
        self,
        surface: pygame.Surface,
        cx: int,
        cy: int,
        radius: int,
        from_deg: float,
        to_deg: float,
        color: tuple[int, int, int],
    ) -> None:
        points = self._rim(cx, cy, radius, from_deg, to_deg)
        pygame.draw.polygon(surface, color, self._xy(points))
        pygame.draw.polygon(surface, GAUGE_RIM, self._xy(points), 2)

    def _rim(
        self,
        cx: int,
        cy: int,
        radius: int,
        from_deg: float,
        to_deg: float,
    ) -> list[ScreenPoint]:
        steps = max(2, int(abs(to_deg - from_deg) / 6))
        points = [ScreenPoint(cx, cy)]
        for step in range(steps + 1):
            deg = from_deg + ((to_deg - from_deg) * step) / steps
            points.append(self._point(cx, cy, radius, deg))
        return points

    def _xy(self, points: list[ScreenPoint]) -> list[tuple[int, int]]:
        return [(point.x, point.y) for point in points]

    def _needle(
        self,
        surface: pygame.Surface,
        cx: int,
        cy: int,
        radius: int,
        angle_deg: float,
    ) -> None:
        tip = self._point(cx, cy, int(radius * 0.86), angle_deg)
        left = self._offset(cx, cy, angle_deg, 12, 10)
        right = self._offset(cx, cy, angle_deg, 12, -10)
        pygame.draw.polygon(
            surface,
            NEEDLE,
            [(tip.x, tip.y), (left.x, left.y), (right.x, right.y)],
        )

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
