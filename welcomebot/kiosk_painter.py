"""Paint one native kiosk frame and remember chip hit boxes."""

import pygame

from welcomebot.chip_hit import ChipHit
from welcomebot.chip_painter import ChipPainter
from welcomebot.chrome_key import ChromeKey
from welcomebot.display_layout import DisplayLayout
from welcomebot.display_palette import ACCENT, BG, BG_DEEP, INK, LAMP, MUTED, REST, ZONE_COLORS
from welcomebot.finish_painter import FinishPainter
from welcomebot.gauge_painter import GaugePainter
from welcomebot.guide_badge_painter import GuideBadgePainter
from welcomebot.i_avatar_store import IAvatarStore
from welcomebot.i_guide_motion_catalog import IGuideMotionCatalog
from welcomebot.i_pose_overlay import IPoseOverlay
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.kiosk_paint_input import KioskPaintInput
from welcomebot.layout_spacing import LAMP_RADIUS, LAMP_SIZE
from welcomebot.preview_mode import PreviewMode
from welcomebot.preview_painter import PreviewPainter
from welcomebot import pygame_ink
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.timeout_painter import TimeoutPainter
from welcomebot.wait_painter import WaitPainter
from welcomebot.wrap_text import wrap_text

_HINT_LIMIT = 3
_LINE_GAP = 2
_TEXT_MIN = 40
_PROMPT_TITLE_OFFSET = 22
_GUIDE_BADGE_SIZE = 56
_GUIDE_BADGE_GAP = 12
_PROMPT_HINT_GAP = 8


class KioskPainter:
    """Draw prompt, chips, gauge, camera preview, and overlays."""

    def __init__(
        self,
        fonts: KioskFonts,
        avatars: IAvatarStore,
        preview_mode: PreviewMode,
        overlay: IPoseOverlay,
        motions: IGuideMotionCatalog,
    ) -> None:
        self._fonts = fonts
        self._avatars = avatars
        self._gauge = GaugePainter(fonts)
        self._chips = ChipPainter(fonts, avatars)
        self._preview = PreviewPainter(preview_mode, overlay)
        self._timeout = TimeoutPainter(fonts)
        self._finish = FinishPainter(fonts)
        self._badge = GuideBadgePainter(avatars, motions)
        self._wait = WaitPainter(fonts, self._badge)
        self._chip_hits: list[ChipHit] = []
        self._chrome: pygame.Surface | None = None
        self._chrome_key: ChromeKey | None = None
        self._prompt_bottom = 0

    def draw(self, surface: pygame.Surface, paint: KioskPaintInput) -> None:
        """Paint the current visit, restoring cached chrome on a live refresh."""
        key = paint.stamp.chrome_key()
        chrome = self._chrome
        if chrome is not None and chrome.get_size() == surface.get_size() and key == self._chrome_key:
            pygame_ink.blit(surface, chrome, ScreenPoint(0, 0))
            self._live(surface, paint)
            return
        self._full(surface, paint)
        self._chrome = surface.copy()
        self._chrome_key = key
        self._wait_overlay(surface, paint)

    def invalidate(self) -> None:
        """Drop the chrome cache after the logical surface is replaced."""
        self._chrome = None
        self._chrome_key = None

    def _full(self, surface: pygame.Surface, paint: KioskPaintInput) -> None:
        layout = paint.layout
        snapshot = paint.snapshot
        pygame_ink.fill(surface, BG)
        pygame_ink.fill_rect(surface, layout.dock, BG_DEEP)
        view = snapshot.view
        self._prompt_bottom = self._prompt(surface, layout, snapshot, paint.now_ms)
        if view.phase == SessionPhase.finish:
            slots = layout.finish_slots(self._prompt_bottom)
            self._finish.draw(surface, slots.panel, snapshot)
            choices = slots.choices
        else:
            choices = layout.choice_slots(self._prompt_bottom)
        self._chip_hits = self._chips.draw(surface, choices, view.choices, paint.hold, paint.aim_zone)
        self._dock(surface, paint)

    def _live(self, surface: pygame.Surface, paint: KioskPaintInput) -> None:
        layout = paint.layout
        view = paint.snapshot.view
        if not self._waiting(view.phase) and self._show_guide(view.phase, view.guide_avatar):
            pygame_ink.fill_rect(surface, self._prompt_band(layout), BG)
            self._prompt_bottom = self._prompt(surface, layout, paint.snapshot, paint.now_ms)
        pygame_ink.fill_rect(surface, layout.dock, BG_DEEP)
        self._dock(surface, paint)
        self._wait_overlay(surface, paint)

    def _dock(self, surface: pygame.Surface, paint: KioskPaintInput) -> None:
        layout = paint.layout
        snapshot = paint.snapshot
        count = max((chip.zone for chip in snapshot.view.choices), default=0)
        self._gauge.draw(
            surface,
            layout.gauge,
            count,
            paint.angle_deg,
            paint.aim_zone,
        )
        ink = ZONE_COLORS.get(paint.aim_zone, REST)
        self._preview.draw(surface, layout.preview, paint.preview_jpeg, paint.pose, ink)
        self._timeout.draw(surface, layout.timeout, snapshot)
        self._lamp(surface, layout, snapshot)

    def zone_at(self, x: int, y: int) -> int:
        """Return the chip zone under a logical point, or 0."""
        for hit in self._chip_hits:
            if hit.rect.contains(x, y):
                return hit.zone
        return 0

    def _prompt(
        self,
        surface: pygame.Surface,
        layout: DisplayLayout,
        snapshot: SessionSnapshot,
        now_ms: int,
    ) -> int:
        view = snapshot.view
        eyebrow = pygame_ink.render(self._fonts.small, view.eyebrow.upper(), ACCENT)
        pygame_ink.blit(surface, eyebrow, ScreenPoint(layout.prompt.x, layout.prompt.y))
        text_x = layout.prompt.x
        text_w = layout.prompt.width
        title_y = layout.prompt.y + _PROMPT_TITLE_OFFSET
        if self._show_guide(view.phase, view.guide_avatar):
            self._badge.draw(
                surface,
                text_x,
                title_y,
                _GUIDE_BADGE_SIZE,
                view.guide_avatar,
                view.guide_motion,
                now_ms,
            )
            text_x += _GUIDE_BADGE_SIZE + _GUIDE_BADGE_GAP
            text_w = max(_TEXT_MIN, text_w - _GUIDE_BADGE_SIZE - _GUIDE_BADGE_GAP)
        for line in wrap_text(self._fonts.title, view.title, text_w):
            rendered = pygame_ink.render(self._fonts.title, line, INK)
            pygame_ink.blit(surface, rendered, ScreenPoint(text_x, title_y))
            title_y += rendered.get_height() + _LINE_GAP
        hint_y = title_y + _PROMPT_HINT_GAP
        if self._show_guide(view.phase, view.guide_avatar):
            hint_y = max(hint_y, layout.prompt.y + _PROMPT_TITLE_OFFSET + _GUIDE_BADGE_SIZE + _PROMPT_HINT_GAP)
        for hint in view.hints[:_HINT_LIMIT]:
            for line in wrap_text(self._fonts.body, hint, layout.prompt.width):
                rendered = pygame_ink.render(self._fonts.body, line, MUTED)
                pygame_ink.blit(surface, rendered, ScreenPoint(layout.prompt.x, hint_y))
                hint_y += rendered.get_height() + _LINE_GAP
        return hint_y

    def _wait_overlay(self, surface: pygame.Surface, paint: KioskPaintInput) -> None:
        if not self._waiting(paint.snapshot.view.phase):
            return
        self._wait.draw(surface, paint.layout.wait, paint.snapshot, paint.now_ms)

    def _prompt_band(self, layout: DisplayLayout) -> ScreenRect:
        height = max(1, self._prompt_bottom - layout.prompt.y)
        return ScreenRect(layout.prompt.x, layout.prompt.y, layout.prompt.width, height)

    def _waiting(self, phase: SessionPhase) -> bool:
        return phase in {SessionPhase.thinking, SessionPhase.preparing}

    def _show_guide(self, phase: SessionPhase, avatar: str) -> bool:
        if avatar == "":
            return False
        return phase not in {SessionPhase.guide, SessionPhase.preparing}

    def _lamp(
        self,
        surface: pygame.Surface,
        layout: DisplayLayout,
        snapshot: SessionSnapshot,
    ) -> None:
        color = LAMP[snapshot.lamp]
        half = LAMP_SIZE // 2
        pygame_ink.circle(
            surface,
            ScreenPoint(layout.lamp.x + half, layout.lamp.y + half),
            LAMP_RADIUS,
            color,
        )
