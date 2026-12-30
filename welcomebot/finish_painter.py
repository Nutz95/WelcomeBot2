"""Paint the finish advice and a floorplan that fills the leftover stage."""

import pygame

from welcomebot.display_palette import ACCENT, DOCK, INK, MUTED, ZONE_COLORS
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot import pygame_ink
from welcomebot.repo_paths import floorplan_path
from welcomebot.scaled_surface import ScaledSurface
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.wrap_text import wrap_text

_FINISH_INSET = 10
_FINISH_RADIUS = 10
_MAP_MIN_HEIGHT = 40
_MAP_PIN_RADIUS = 7
_LINE_GAP = 2
_CAPTION_GAP = 6
_CAPTION_AFTER = 10
_MAP_TOP_GAP = 4
_MAP_BOTTOM_GAP = 14
_PIN_LABEL_DX = 10
_PIN_LABEL_DY = 8
_ZONE_CYCLE = 4


class FinishPainter:
    """Advice on top, then a map that uses every remaining pixel."""

    def __init__(self, fonts: KioskFonts) -> None:
        self._fonts = fonts
        self._plan = ScaledSurface(floorplan_path())

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        snapshot: SessionSnapshot,
    ) -> None:
        """Fill the finish slot with wrapped advice and the salon map."""
        pygame_ink.fill_rect(surface, rect, DOCK, _FINISH_RADIUS)
        y = rect.y + _FINISH_INSET
        for line in wrap_text(self._fonts.body, snapshot.view.advice, rect.width - _FINISH_INSET * 2):
            rendered = pygame_ink.render(self._fonts.body, line, INK)
            pygame_ink.blit(surface, rendered, ScreenPoint(rect.x + _FINISH_INSET, y))
            y += rendered.get_height() + _LINE_GAP
        label = snapshot.finish_map_label
        if label:
            caption = pygame_ink.render(self._fonts.small, label.upper(), MUTED)
            pygame_ink.blit(surface, caption, ScreenPoint(rect.x + _FINISH_INSET, y + _CAPTION_GAP))
            y += caption.get_height() + _CAPTION_AFTER
        map_rect = ScreenRect(
            rect.x + _FINISH_INSET,
            y + _MAP_TOP_GAP,
            max(1, rect.width - _FINISH_INSET * 2),
            max(_MAP_MIN_HEIGHT, rect.y + rect.height - y - _MAP_BOTTOM_GAP),
        )
        plan = self._plan.scaled(map_rect.width, map_rect.height)
        pygame_ink.blit(surface, plan, ScreenPoint(map_rect.x, map_rect.y))
        self._pins(surface, map_rect, snapshot)

    def _pins(
        self,
        surface: pygame.Surface,
        map_rect: ScreenRect,
        snapshot: SessionSnapshot,
    ) -> None:
        for index, pin in enumerate(snapshot.stand_pins):
            point = ScreenPoint(
                map_rect.x + int(pin.x * map_rect.width),
                map_rect.y + int(pin.y * map_rect.height),
            )
            color = ZONE_COLORS.get((index % _ZONE_CYCLE) + 1, ACCENT)
            pygame_ink.circle(surface, point, _MAP_PIN_RADIUS, color)
            label = pygame_ink.render(self._fonts.small, pin.title, INK)
            pygame_ink.blit(
                surface,
                label,
                ScreenPoint(point.x + _PIN_LABEL_DX, point.y - _PIN_LABEL_DY),
            )
