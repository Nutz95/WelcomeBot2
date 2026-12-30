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
from welcomebot.i_pose_overlay import IPoseOverlay
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.kiosk_paint_input import KioskPaintInput
from welcomebot.preview_mode import PreviewMode
from welcomebot.preview_painter import PreviewPainter
from welcomebot.screen_rect import ScreenRect
from welcomebot.session_phase import SessionPhase
from welcomebot.session_snapshot import SessionSnapshot
from welcomebot.timeout_painter import TimeoutPainter
from welcomebot.wait_painter import WaitPainter
from welcomebot.wrap_text import wrap_text


class KioskPainter:
    """Draw prompt, chips, gauge, camera preview, and overlays."""

    def __init__(
        self,
        fonts: KioskFonts,
        avatars: IAvatarStore,
        preview_mode: PreviewMode,
        overlay: IPoseOverlay,
    ) -> None:
        self._fonts = fonts
        self._avatars = avatars
        self._gauge = GaugePainter(fonts)
        self._chips = ChipPainter(fonts, avatars)
        self._preview = PreviewPainter(preview_mode, overlay)
        self._timeout = TimeoutPainter(fonts)
        self._finish = FinishPainter(fonts)
        self._badge = GuideBadgePainter(avatars)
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
            surface.blit(chrome, (0, 0))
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
        surface.fill(BG)
        pygame.draw.rect(
            surface,
            BG_DEEP,
            (layout.dock.x, layout.dock.y, layout.dock.width, layout.dock.height),
        )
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
            pygame.draw.rect(
                surface,
                BG,
                (layout.prompt.x, layout.prompt.y, layout.prompt.width, layout.prompt.height),
            )
            self._prompt(surface, layout, paint.snapshot, paint.now_ms)
        pygame.draw.rect(
            surface,
            BG_DEEP,
            (layout.dock.x, layout.dock.y, layout.dock.width, layout.dock.height),
        )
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
        eyebrow = self._fonts.small.render(view.eyebrow.upper(), True, ACCENT)
        surface.blit(eyebrow, (layout.prompt.x, layout.prompt.y))
        text_x = layout.prompt.x
        text_w = layout.prompt.width
        title_y = layout.prompt.y + 22
        if self._show_guide(view.phase, view.guide_avatar):
            size = 56
            self._badge.draw(
                surface,
                text_x,
                title_y,
                size,
                view.guide_avatar,
                view.guide_motion,
                now_ms,
            )
            text_x += size + 12
            text_w = max(40, text_w - size - 12)
        for line in wrap_text(self._fonts.title, view.title, text_w):
            rendered = self._fonts.title.render(line, True, INK)
            surface.blit(rendered, (text_x, title_y))
            title_y += rendered.get_height() + 2
        hint_y = title_y + 8
        if self._show_guide(view.phase, view.guide_avatar):
            hint_y = max(hint_y, layout.prompt.y + 22 + 56 + 8)
        for hint in view.hints[:3]:
            for line in wrap_text(self._fonts.body, hint, layout.prompt.width):
                rendered = self._fonts.body.render(line, True, MUTED)
                surface.blit(rendered, (layout.prompt.x, hint_y))
                hint_y += rendered.get_height() + 2
        return hint_y

    def _wait_overlay(self, surface: pygame.Surface, paint: KioskPaintInput) -> None:
        if not self._waiting(paint.snapshot.view.phase):
            return
        self._wait.draw(surface, paint.layout.wait, paint.snapshot, paint.now_ms)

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
        color = LAMP.get(snapshot.lamp.value, LAMP["off"])
        pygame.draw.circle(
            surface,
            color,
            (layout.lamp.x + 9, layout.lamp.y + 9),
            8,
        )
