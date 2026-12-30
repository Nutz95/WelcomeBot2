"""Draw the default wait buddy with a bob and a blink."""

import math

import pygame

from welcomebot.display_palette import ACCENT, BUDDY_EYE
from welcomebot import pygame_ink
from welcomebot.screen_rect import ScreenRect

_BOB_AMP = 6
_BOB_PERIOD = 140.0
_WIDTH = 120
_HEIGHT = 88
_RADIUS = 36
_BLINK_PERIOD_MS = 1200
_BLINK_MS = 140
_BLINK_HEIGHT = 4
_EYE_HEIGHT = 18
_EYE_WIDTH = 14
_EYE_Y = 34
_LEFT_EYE_X = 34
_RIGHT_EYE_X = 72


class WaitBuddyPainter:
    """Yellow face used while the salon is preparing and no guide is chosen."""

    def draw(self, surface: pygame.Surface, cx: int, cy: int, now_ms: int) -> None:
        """Blit the buddy centered on the given point."""
        bob = int(_BOB_AMP * math.sin(now_ms / _BOB_PERIOD))
        left = cx - _WIDTH // 2
        top = cy - _HEIGHT // 2 + bob
        pygame_ink.fill_rect(surface, ScreenRect(left, top, _WIDTH, _HEIGHT), ACCENT, _RADIUS)
        blink = (now_ms // _BLINK_PERIOD_MS) % 2 == 1 and (now_ms % _BLINK_PERIOD_MS) < _BLINK_MS
        eye_h = _BLINK_HEIGHT if blink else _EYE_HEIGHT
        eye_y = top + _EYE_Y + (_EYE_HEIGHT - eye_h) // 2
        pygame_ink.ellipse(surface, ScreenRect(left + _LEFT_EYE_X, eye_y, _EYE_WIDTH, eye_h), BUDDY_EYE)
        pygame_ink.ellipse(surface, ScreenRect(left + _RIGHT_EYE_X, eye_y, _EYE_WIDTH, eye_h), BUDDY_EYE)
