"""Pixel fonts scaled from the shorter logical side."""

import pygame

_FONT_NAMES = "segoeui,dejavusans,freesans,liberation sans"
_FONT_REF_PX = 1080
_FONT_SCALE_MIN = 0.7
_FONT_SCALE_MAX = 1.15
_TITLE_PX = 32
_TITLE_MIN_PX = 22
_BODY_PX = 20
_BODY_MIN_PX = 16
_SMALL_PX = 15
_SMALL_MIN_PX = 13
_CHIP_PX = 18
_CHIP_MIN_PX = 15
_WAIT_PX = 24
_WAIT_MIN_PX = 18


class KioskFonts:
    """Title, body, and chip fonts for one layout size."""

    def __init__(self, logical_width: int, logical_height: int) -> None:
        pygame.font.init()
        ref = min(max(1, logical_width), max(1, logical_height))
        scale = max(_FONT_SCALE_MIN, min(_FONT_SCALE_MAX, ref / _FONT_REF_PX))
        self.title = self._font(max(_TITLE_MIN_PX, int(_TITLE_PX * scale)), True)
        self.body = self._font(max(_BODY_MIN_PX, int(_BODY_PX * scale)), False)
        self.small = self._font(max(_SMALL_MIN_PX, int(_SMALL_PX * scale)), False)
        self.chip = self._font(max(_CHIP_MIN_PX, int(_CHIP_PX * scale)), True)
        self.wait = self._font(max(_WAIT_MIN_PX, int(_WAIT_PX * scale)), True)

    def _font(self, size: int, bold: bool) -> pygame.font.Font:
        path = pygame.font.match_font(_FONT_NAMES, bold=bold)
        if path:
            return pygame.font.Font(path, size)
        return pygame.font.Font(None, size)
