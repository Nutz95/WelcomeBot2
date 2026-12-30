"""Paint the labeled countdown bar under the camera preview."""

import pygame

from welcomebot.display_palette import MUTED, TIMEOUT_ALERT, TIMEOUT_OK, TIMEOUT_TRACK, TIMEOUT_WARN
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_snapshot import SessionSnapshot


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
        caption = self._fonts.small.render(label, True, MUTED)
        surface.blit(caption, (rect.x, rect.y))
        bar_y = rect.y + caption.get_height() + 4
        bar_h = max(8, rect.y + rect.height - bar_y)
        pygame.draw.rect(
            surface,
            TIMEOUT_TRACK,
            (rect.x, bar_y, rect.width, bar_h),
            border_radius=6,
        )
        fill_w = int(rect.width * ratio)
        if fill_w <= 0:
            return
        fill = TIMEOUT_OK
        if ratio <= 0.25:
            fill = TIMEOUT_ALERT
        elif ratio <= 0.5:
            fill = TIMEOUT_WARN
        pygame.draw.rect(
            surface,
            fill,
            (rect.x, bar_y, fill_w, bar_h),
            border_radius=6,
        )
