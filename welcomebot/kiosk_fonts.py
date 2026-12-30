"""Pixel fonts scaled from the shorter logical side."""

import pygame

_FONT_NAMES = "segoeui,dejavusans,freesans,liberation sans"


class KioskFonts:
    """Title, body, and chip fonts for one layout size."""

    def __init__(self, logical_width: int, logical_height: int) -> None:
        pygame.font.init()
        ref = min(max(1, logical_width), max(1, logical_height))
        scale = max(0.7, min(1.15, ref / 1080.0))
        self.title = self._font(max(22, int(32 * scale)), True)
        self.body = self._font(max(16, int(20 * scale)), False)
        self.small = self._font(max(13, int(15 * scale)), False)
        self.chip = self._font(max(15, int(18 * scale)), True)
        self.wait = self._font(max(18, int(24 * scale)), True)

    def _font(self, size: int, bold: bool) -> pygame.font.Font:
        path = pygame.font.match_font(_FONT_NAMES, bold=bold)
        if path:
            return pygame.font.Font(path, size)
        return pygame.font.Font(None, size)
