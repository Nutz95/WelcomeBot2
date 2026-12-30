"""Paint the preparing and thinking overlay with a moving face and a live hint."""

import math

import pygame

from welcomebot.display_palette import ACCENT, INK, WAIT_PILL, WAIT_VEIL
from welcomebot.guide_badge_painter import GuideBadgePainter
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot import pygame_ink
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.wait_buddy_painter import WaitBuddyPainter
from welcomebot.wrap_text import wrap_text

_TEXT_INSET = 48
_TEXT_MIN = 40
_BADGE_HALF = 60
_BADGE_LIFT = 150
_BADGE_SIZE = 120
_BUDDY_LIFT = 78
_TITLE_DROP = 16
_LINE_GAP = 2
_HINT_DROP = 28
_POP_START = 0.92
_POP_SPAN = 0.08
_POP_MS = 550.0
_POP_DONE = 0.999
_HINT_BOB = 6
_HINT_PERIOD = 220.0
_PILL_TEXT_INSET = 56
_PILL_LINE_GAP = 4
_PILL_PAD_X = 22
_PILL_PAD_Y = 16
_PILL_GLOW = 8
_PILL_GLOW_ALPHA = 36
_PILL_OUTER_RADIUS = 22
_PILL_RADIUS = 18
_PILL_STROKE = 3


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
        pygame_ink.blit(surface, self._veil(rect.width, rect.height), ScreenPoint(rect.x, rect.y))
        view = snapshot.view
        cx = rect.x + rect.width // 2
        cy = rect.y + rect.height // 2
        text_w = max(_TEXT_MIN, rect.width - _TEXT_INSET)
        if view.guide_avatar:
            self._badge.draw(
                surface,
                cx - _BADGE_HALF,
                cy - _BADGE_LIFT,
                _BADGE_SIZE,
                view.guide_avatar,
                view.guide_motion,
                now_ms,
            )
        else:
            self._buddy.draw(surface, cx, cy - _BUDDY_LIFT, now_ms)
        title_y = cy + _TITLE_DROP
        for rendered in self._title(view.title, text_w):
            pygame_ink.blit(
                surface,
                rendered,
                ScreenPoint(cx - rendered.get_width() // 2, title_y),
            )
            title_y += rendered.get_height() + _LINE_GAP
        hint = view.hints[0] if view.hints else ""
        self._hint(surface, cx, title_y + _HINT_DROP, text_w, hint, now_ms)

    def _veil(self, width: int, height: int) -> pygame.Surface:
        key = f"{width}x{height}"
        cached = self._overlay
        if cached is not None and self._overlay_size == key:
            return cached
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame_ink.fill(overlay, WAIT_VEIL)
        self._overlay = overlay
        self._overlay_size = key
        return overlay

    def _title(self, title: str, text_w: int) -> list[pygame.Surface]:
        key = f"{title}:{text_w}"
        if key == self._title_key:
            return self._title_lines
        lines = wrap_text(self._fonts.title, title, text_w)
        self._title_lines = [pygame_ink.render(self._fonts.title, line, INK) for line in lines]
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
        pop = _POP_START + _POP_SPAN * min(1.0, age / _POP_MS)
        bob = 0 if age < _POP_MS else int(_HINT_BOB * math.sin((age - _POP_MS) / _HINT_PERIOD))
        pill = self._cached_pill(hint, text_w)
        if pop < _POP_DONE:
            pill = pygame.transform.smoothscale(
                pill,
                (
                    max(1, int(pill.get_width() * pop)),
                    max(1, int(pill.get_height() * pop)),
                ),
            )
        pygame_ink.blit(surface, pill, ScreenPoint(cx - pill.get_width() // 2, y + bob))

    def _cached_pill(self, hint: str, text_w: int) -> pygame.Surface:
        key = f"{hint}:{text_w}"
        cached = self._pill_surface
        if cached is not None and key == self._pill_key:
            return cached
        lines = wrap_text(self._fonts.wait, hint, text_w - _PILL_TEXT_INSET)
        rendered = [pygame_ink.render(self._fonts.wait, line, ACCENT) for line in lines]
        block_w = max(item.get_width() for item in rendered)
        block_h = sum(item.get_height() + _PILL_LINE_GAP for item in rendered)
        pill = self._pill(rendered, block_w, block_h, _PILL_PAD_X, _PILL_PAD_Y)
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
        width = block_w + pad_x * 2 + _PILL_GLOW * 2
        height = block_h + pad_y * 2 + _PILL_GLOW * 2
        pill = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame_ink.fill_rect(pill, ScreenRect(0, 0, width, height), ACCENT.with_alpha(_PILL_GLOW_ALPHA), _PILL_OUTER_RADIUS)
        box = ScreenRect(_PILL_GLOW, _PILL_GLOW, width - _PILL_GLOW * 2, height - _PILL_GLOW * 2)
        pygame_ink.fill_rect(pill, box, WAIT_PILL, _PILL_RADIUS)
        pygame_ink.stroke_rect(pill, box, ACCENT, _PILL_STROKE, _PILL_RADIUS)
        text_y = _PILL_GLOW + pad_y
        for item in rendered:
            pygame_ink.blit(pill, item, ScreenPoint((width - item.get_width()) // 2, text_y))
            text_y += item.get_height() + _PILL_LINE_GAP
        return pill
