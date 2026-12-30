"""Paint the preparing and thinking overlay with a moving face and a live hint."""

import math

import pygame

from welcomebot.display_palette import ACCENT, INK, WAIT_PILL, WAIT_VEIL
from welcomebot.guide_badge_painter import GuideBadgePainter
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.wait_buddy_painter import WaitBuddyPainter
from welcomebot.wrap_text import wrap_text


class WaitPainter:
    """Cover the stage, animate the face, and bob the waiting hint."""

    def __init__(self, fonts: KioskFonts, badge: GuideBadgePainter) -> None:
        self._fonts = fonts
        self._badge = badge
        self._buddy = WaitBuddyPainter()
        self._seen_hint = ""
        self._hint_at = 0
        self._overlay: pygame.Surface | None = None
        self._overlay_size = ""
        self._title_key = ""
        self._title_lines: list[pygame.Surface] = []
        self._pill_key = ""
        self._pill_surface: pygame.Surface | None = None

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        snapshot: SessionSnapshot,
        now_ms: int,
    ) -> None:
        """Draw the wait overlay for preparation or the model pause."""
        surface.blit(self._veil(rect.width, rect.height), (rect.x, rect.y))
        view = snapshot.view
        cx = rect.x + rect.width // 2
        cy = rect.y + rect.height // 2
        text_w = max(40, rect.width - 48)
        if view.guide_avatar:
            self._badge.draw(
                surface,
                cx - 60,
                cy - 150,
                120,
                view.guide_avatar,
                view.guide_motion,
                now_ms,
            )
        else:
            self._buddy.draw(surface, cx, cy - 78, now_ms)
        title_y = cy + 16
        for rendered in self._title(view.title, text_w):
            surface.blit(rendered, (cx - rendered.get_width() // 2, title_y))
            title_y += rendered.get_height() + 2
        hint = view.hints[0] if view.hints else ""
        self._hint(surface, cx, title_y + 28, text_w, hint, now_ms)

    def _veil(self, width: int, height: int) -> pygame.Surface:
        key = f"{width}x{height}"
        cached = self._overlay
        if cached is not None and self._overlay_size == key:
            return cached
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill(WAIT_VEIL)
        self._overlay = overlay
        self._overlay_size = key
        return overlay

    def _title(self, title: str, text_w: int) -> list[pygame.Surface]:
        key = f"{title}:{text_w}"
        if key == self._title_key:
            return self._title_lines
        lines = wrap_text(self._fonts.title, title, text_w)
        self._title_lines = [self._fonts.title.render(line, True, INK) for line in lines]
        self._title_key = key
        return self._title_lines

    def _hint(
        self,
        surface: pygame.Surface,
        cx: int,
        y: int,
        text_w: int,
        hint: str,
        now_ms: int,
    ) -> None:
        if hint == "":
            self._seen_hint = ""
            return
        if hint != self._seen_hint:
            self._seen_hint = hint
            self._hint_at = now_ms
        age = max(0, now_ms - self._hint_at)
        pop = 0.92 + 0.08 * min(1.0, age / 550.0)
        bob = 0 if age < 550 else int(6 * math.sin((age - 550) / 220.0))
        pill = self._cached_pill(hint, text_w)
        if pop < 0.999:
            pill = pygame.transform.smoothscale(
                pill,
                (
                    max(1, int(pill.get_width() * pop)),
                    max(1, int(pill.get_height() * pop)),
                ),
            )
        surface.blit(pill, (cx - pill.get_width() // 2, y + bob))

    def _cached_pill(self, hint: str, text_w: int) -> pygame.Surface:
        key = f"{hint}:{text_w}"
        cached = self._pill_surface
        if cached is not None and key == self._pill_key:
            return cached
        lines = wrap_text(self._fonts.wait, hint, text_w - 56)
        rendered = [self._fonts.wait.render(line, True, ACCENT) for line in lines]
        block_w = max(item.get_width() for item in rendered)
        block_h = sum(item.get_height() + 4 for item in rendered)
        pill = self._pill(rendered, block_w, block_h, 22, 16)
        self._pill_key = key
        self._pill_surface = pill
        return pill

    def _pill(
        self,
        rendered: list[pygame.Surface],
        block_w: int,
        block_h: int,
        pad_x: int,
        pad_y: int,
    ) -> pygame.Surface:
        glow = 8
        width = block_w + pad_x * 2 + glow * 2
        height = block_h + pad_y * 2 + glow * 2
        pill = pygame.Surface((width, height), pygame.SRCALPHA)
        outer = pygame.Rect(0, 0, width, height)
        pygame.draw.rect(pill, (*ACCENT, 36), outer, border_radius=22)
        box = pygame.Rect(glow, glow, width - glow * 2, height - glow * 2)
        pygame.draw.rect(pill, WAIT_PILL, box, border_radius=18)
        pygame.draw.rect(pill, ACCENT, box, 3, border_radius=18)
        text_y = glow + pad_y
        for item in rendered:
            pill.blit(item, ((width - item.get_width()) // 2, text_y))
            text_y += item.get_height() + 4
        return pill
