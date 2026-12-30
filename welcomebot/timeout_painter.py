"""Paint the labeled countdown bar under the camera preview."""

import pygame

from welcomebot.display_palette import MUTED, TIMEOUT_ALERT, TIMEOUT_OK, TIMEOUT_TRACK, TIMEOUT_WARN
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot import pygame_ink
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_snapshot import SessionSnapshot

_CAPTION_GAP = 4
_BAR_MIN = 8
_BAR_RADIUS = 6
_ALERT_RATIO = 0.25
_WARN_RATIO = 0.5


class TimeoutPainter:
    """Show remaining time with a green, orange, then red fill."""

    def __init__(self, fonts: KioskFonts) -> None:
        self._fonts = fonts

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        snapshot: SessionSnapshot,
    ) -> None:
        """Draw the active meter, or nothing when no countdown runs."""
        view = snapshot.view
        if view.timeout_kind == "" or view.timeout_total_sec <= 0:
            return
        ratio = max(0.0, min(1.0, view.timeout_remaining_sec / view.timeout_total_sec))
        label = (
            snapshot.timeout_reading_label
            if view.timeout_kind == "reading"
            else snapshot.timeout_idle_label
        )
        caption = pygame_ink.render(self._fonts.small, label, MUTED)
        pygame_ink.blit(surface, caption, ScreenPoint(rect.x, rect.y))
        bar_y = rect.y + caption.get_height() + _CAPTION_GAP
        bar_h = max(_BAR_MIN, rect.y + rect.height - bar_y)
        track = ScreenRect(rect.x, bar_y, rect.width, bar_h)
        pygame_ink.fill_rect(surface, track, TIMEOUT_TRACK, _BAR_RADIUS)
        fill_w = int(rect.width * ratio)
        if fill_w <= 0:
            return
        fill = TIMEOUT_OK
        if ratio <= _ALERT_RATIO:
            fill = TIMEOUT_ALERT
        elif ratio <= _WARN_RATIO:
            fill = TIMEOUT_WARN
        pygame_ink.fill_rect(
            surface,
            ScreenRect(rect.x, bar_y, fill_w, bar_h),
            fill,
            _BAR_RADIUS,
        )
