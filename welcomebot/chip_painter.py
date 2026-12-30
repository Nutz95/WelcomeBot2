"""Paint color-matched choice chips and remember hit boxes."""

import pygame

from welcomebot.chip_hit import ChipHit
from welcomebot.choice_hold_step import ChoiceHoldStep
from welcomebot.display_palette import CHIP, CHIP_ACTIVE, CHIP_DIGIT, INK, MUTED, WHITE, ZONE_COLORS
from welcomebot.i_avatar_store import IAvatarStore
from welcomebot.kiosk_fonts import KioskFonts
from welcomebot.offered_choice import OfferedChoice
from welcomebot.screen_rect import ScreenRect
from welcomebot.wrap_text import wrap_text

_ORB = 48
_TEXT_PAD = 14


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
        gap = 10
        text_w = self._text_width(rect.width)
        wrapped = [self._fit_lines(chip.label, text_w) for chip in chips]
        heights = self._heights(wrapped, rect.height, gap)
        y = rect.y
        for chip, lines, chip_h in zip(chips, wrapped, heights):
            chip_rect = ScreenRect(rect.x, y, rect.width, chip_h)
            hits.append(ChipHit(zone=chip.zone, rect=chip_rect))
            self._chip(surface, chip_rect, chip, lines, hold, aim_zone)
            y += chip_h + gap
        return hits

    def _text_width(self, chip_width: int) -> int:
        return max(40, chip_width - _ORB - _TEXT_PAD * 2 - 8)

    def _fit_lines(self, label: str, text_w: int) -> list[str]:
        width = text_w
        lines = wrap_text(self._fonts.chip, label, width)
        while width > 40 and any(self._fonts.chip.size(line)[0] > text_w for line in lines):
            width -= 8
            lines = wrap_text(self._fonts.chip, label, width)
        return lines

    def _heights(self, wrapped: list[list[str]], available: int, gap: int) -> list[int]:
        line_h = self._fonts.chip.get_height() + 2
        heights = [max(56, len(lines) * line_h + 20) for lines in wrapped]
        total = sum(heights) + gap * max(0, len(heights) - 1)
        if total <= available or not heights:
            return heights
        even = max(48, (available - gap * (len(heights) - 1)) // len(heights))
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
        pygame.draw.rect(surface, fill, (rect.x, rect.y, rect.width, rect.height), border_radius=18)
        if active:
            glow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            pygame.draw.rect(
                glow,
                (*color, 48),
                glow.get_rect().inflate(-4, -4),
                border_radius=16,
            )
            surface.blit(glow, (rect.x, rect.y))
        border = 5 if active else 2
        pygame.draw.rect(surface, color, (rect.x, rect.y, rect.width, rect.height), border, border_radius=18)
        progress = hold.progress if hold.holding_zone == chip.zone else 0.0
        self._orb(surface, rect, chip, color, progress)
        self._label(surface, rect, lines, INK if not active else color)

    def _label(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        lines: list[str],
        color: tuple[int, int, int],
    ) -> None:
        text_x = rect.x + _ORB + _TEXT_PAD
        text_w = self._text_width(rect.width)
        line_h = self._fonts.chip.get_height()
        block_h = len(lines) * line_h
        y = rect.y + max(4, (rect.height - block_h) // 2)
        previous = surface.get_clip()
        surface.set_clip(pygame.Rect(text_x, rect.y + 4, text_w, max(1, rect.height - 8)))
        for line in lines:
            rendered = self._fonts.chip.render(line, True, color)
            surface.blit(rendered, (text_x, y))
            y += line_h
        surface.set_clip(previous)

    def _orb(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        chip: OfferedChoice,
        color: tuple[int, int, int],
        progress: float,
    ) -> None:
        cx = rect.x + _ORB // 2 + 6
        cy = rect.y + rect.height // 2
        radius = _ORB // 2 - 4
        pygame.draw.circle(surface, color, (cx, cy), radius)
        if chip.avatar:
            avatar = self._avatars.surface(chip.avatar, radius * 2 - 4)
            surface.blit(avatar, (cx - avatar.get_width() // 2, cy - avatar.get_height() // 2))
        else:
            digit = self._fonts.chip.render(str(chip.zone), True, CHIP_DIGIT)
            surface.blit(digit, (cx - digit.get_width() // 2, cy - digit.get_height() // 2))
        if progress > 0:
            ring = pygame.Rect(cx - radius - 4, cy - radius - 4, (radius + 4) * 2, (radius + 4) * 2)
            pygame.draw.arc(surface, WHITE, ring, 1.57, 1.57 + progress * 6.28, 4)
