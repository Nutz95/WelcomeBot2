"""Paint the finish advice and a floorplan that fills the leftover stage."""

import pygame

from welcomebot.display_palette import ACCENT, DOCK, INK, MAP, MUTED, ZONE_COLORS
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.wrap_text import wrap_text


class FinishPainter:
    """Advice on top, then a map that uses every remaining pixel."""

    def __init__(self, fonts: KioskFonts) -> None:
        self._fonts = fonts

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        snapshot: SessionSnapshot,
    ) -> None:
        """Fill the finish slot with wrapped advice and the salon map."""
        pygame.draw.rect(
            surface,
            DOCK,
            (rect.x, rect.y, rect.width, rect.height),
            border_radius=10,
        )
        y = rect.y + 10
        for line in wrap_text(self._fonts.body, snapshot.view.advice, rect.width - 20):
            rendered = self._fonts.body.render(line, True, INK)
            surface.blit(rendered, (rect.x + 10, y))
            y += rendered.get_height() + 2
        label = snapshot.finish_map_label
        if label:
            caption = self._fonts.small.render(label.upper(), True, MUTED)
            surface.blit(caption, (rect.x + 10, y + 6))
            y += caption.get_height() + 10
        map_rect = ScreenRect(
            rect.x + 10,
            y + 4,
            max(1, rect.width - 20),
            max(40, rect.y + rect.height - y - 14),
        )
        pygame.draw.rect(
            surface,
            MAP,
            (map_rect.x, map_rect.y, map_rect.width, map_rect.height),
            border_radius=8,
        )
        self._pins(surface, map_rect, snapshot)

    def _pins(
        self,
        surface: pygame.Surface,
        map_rect: ScreenRect,
        snapshot: SessionSnapshot,
    ) -> None:
        for index, pin in enumerate(snapshot.stand_pins):
            px = map_rect.x + int(pin.x * map_rect.width)
            py = map_rect.y + int(pin.y * map_rect.height)
            color = ZONE_COLORS.get((index % 4) + 1, ACCENT)
            pygame.draw.circle(surface, color, (px, py), 7)
            label = self._fonts.small.render(pin.title, True, INK)
            surface.blit(label, (px + 10, py - 8))
