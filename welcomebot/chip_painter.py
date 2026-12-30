"""Paint color-matched choice chips and remember hit boxes."""

import pygame

from welcomebot.chip_hit import ChipHit
from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.display_palette import CHIP, CHIP_ACTIVE, CHIP_DIGIT, INK, MUTED, WHITE, ZONE_COLORS
from welcomebot.i_avatar_store import IAvatarStore
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.offered_choice import OfferedChoice
from welcomebot import pygame_ink
from welcomebot.rgb_color import RgbColor
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect
from welcomebot.wrap_text import wrap_text

_CHIP_GAP = 10
_CHIP_ORB = 48
_CHIP_TEXT_PAD = 14
_CHIP_RADIUS = 18
_CHIP_MIN_HEIGHT = 56
_CHIP_EVEN_MIN = 48
_GLOW_ALPHA = 48
_GLOW_INSET = 4
_GLOW_RADIUS = 16
_ACTIVE_BORDER = 5
_IDLE_BORDER = 2
_ORB_INSET = 6
_ORB_RADIUS_PAD = 4
_AVATAR_PAD = 4
_RING_PAD = 4
_RING_WIDTH = 4
_ARC_START = 1.57
_ARC_SPAN = 6.28
_TEXT_MIN = 40
_WRAP_STEP = 8
_LINE_EXTRA = 2
_CHIP_PAD_Y = 20
_CLIP_INSET = 4
_CLIP_SHRINK = 8


class ChipPainter:
    """Draw numbered chips whose colors match the gauge slices."""

    def __init__(self, fonts: KioskFonts, avatars: IAvatarStore) -> None:
        self._fonts = fonts
        self._avatars = avatars

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        chips: list[OfferedChoice],
        hold: ChoiceHoldStep,
        aim_zone: int,
    ) -> list[ChipHit]:
        """Paint chips and return click targets."""
        hits: list[ChipHit] = []
        if not chips:
            return hits
        text_w = self._text_width(rect.width)
        wrapped = [self._fit_lines(chip.label, text_w) for chip in chips]
        heights = self._heights(wrapped, rect.height, _CHIP_GAP)
        y = rect.y
        for chip, lines, chip_h in zip(chips, wrapped, heights):
            chip_rect = ScreenRect(rect.x, y, rect.width, chip_h)
            hits.append(ChipHit(zone=chip.zone, rect=chip_rect))
            self._chip(surface, chip_rect, chip, lines, hold, aim_zone)
            y += chip_h + _CHIP_GAP
        return hits

    def _text_width(self, chip_width: int) -> int:
        return max(_TEXT_MIN, chip_width - _CHIP_ORB - _CHIP_TEXT_PAD * 2 - _WRAP_STEP)

    def _fit_lines(self, label: str, text_w: int) -> list[str]:
        width = text_w
        lines = wrap_text(self._fonts.chip, label, width)
        while width > _TEXT_MIN and any(self._fonts.chip.size(line)[0] > text_w for line in lines):
            width -= _WRAP_STEP
            lines = wrap_text(self._fonts.chip, label, width)
        return lines

    def _heights(self, wrapped: list[list[str]], available: int, gap: int) -> list[int]:
        line_h = self._fonts.chip.get_height() + _LINE_EXTRA
        heights = [max(_CHIP_MIN_HEIGHT, len(lines) * line_h + _CHIP_PAD_Y) for lines in wrapped]
        total = sum(heights) + gap * max(0, len(heights) - 1)
        if total <= available or not heights:
            return heights
        even = max(_CHIP_EVEN_MIN, (available - gap * (len(heights) - 1)) // len(heights))
        return [even for _ in heights]

    def _chip(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        chip: OfferedChoice,
        lines: list[str],
        hold: ChoiceHoldStep,
        aim_zone: int,
    ) -> None:
        color = ZONE_COLORS.get(chip.zone, MUTED)
        active = chip.zone == aim_zone or chip.zone == hold.holding_zone
        fill = CHIP if not active else CHIP_ACTIVE
        pygame_ink.fill_rect(surface, rect, fill, _CHIP_RADIUS)
        if active:
            self._glow(surface, rect, color)
        border = _ACTIVE_BORDER if active else _IDLE_BORDER
        pygame_ink.stroke_rect(surface, rect, color, border, _CHIP_RADIUS)
        progress = hold.progress if hold.holding_zone == chip.zone else 0.0
        self._orb(surface, rect, chip, color, progress)
        self._label(surface, rect, lines, INK if not active else color)

    def _glow(self, surface: pygame.Surface, rect: ScreenRect, color: RgbColor) -> None:
        glow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        inner = ScreenRect(
            _GLOW_INSET,
            _GLOW_INSET,
            max(1, rect.width - _GLOW_INSET * 2),
            max(1, rect.height - _GLOW_INSET * 2),
        )
        pygame_ink.fill_rect(glow, inner, color.with_alpha(_GLOW_ALPHA), _GLOW_RADIUS)
        pygame_ink.blit(surface, glow, ScreenPoint(rect.x, rect.y))

    def _label(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        lines: list[str],
        color: RgbColor,
    ) -> None:
        text_x = rect.x + _CHIP_ORB + _CHIP_TEXT_PAD
        text_w = self._text_width(rect.width)
        line_h = self._fonts.chip.get_height()
        block_h = len(lines) * line_h
        y = rect.y + max(_CLIP_INSET, (rect.height - block_h) // 2)
        previous = surface.get_clip()
        surface.set_clip(
            pygame.Rect(text_x, rect.y + _CLIP_INSET, text_w, max(1, rect.height - _CLIP_SHRINK))
        )
        for line in lines:
            rendered = pygame_ink.render(self._fonts.chip, line, color)
            pygame_ink.blit(surface, rendered, ScreenPoint(text_x, y))
            y += line_h
        surface.set_clip(previous)

    def _orb(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        chip: OfferedChoice,
        color: RgbColor,
        progress: float,
    ) -> None:
        center = ScreenPoint(rect.x + _CHIP_ORB // 2 + _ORB_INSET, rect.y + rect.height // 2)
        radius = _CHIP_ORB // 2 - _ORB_RADIUS_PAD
        pygame_ink.circle(surface, center, radius, color)
        if chip.avatar:
            avatar = self._avatars.surface(chip.avatar, radius * 2 - _AVATAR_PAD)
            pygame_ink.blit(
                surface,
                avatar,
                ScreenPoint(
                    center.x - avatar.get_width() // 2,
                    center.y - avatar.get_height() // 2,
                ),
            )
        else:
            digit = pygame_ink.render(self._fonts.chip, str(chip.zone), CHIP_DIGIT)
            pygame_ink.blit(
                surface,
                digit,
                ScreenPoint(
                    center.x - digit.get_width() // 2,
                    center.y - digit.get_height() // 2,
                ),
            )
        if progress > 0:
            ring = ScreenRect(
                center.x - radius - _RING_PAD,
                center.y - radius - _RING_PAD,
                (radius + _RING_PAD) * 2,
                (radius + _RING_PAD) * 2,
            )
            pygame_ink.arc(surface, ring, WHITE, _ARC_START, _ARC_START + progress * _ARC_SPAN, _RING_WIDTH)
