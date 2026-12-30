"""Draw the default wait buddy with a bob and a blink."""

import math

import pygame

from welcomebot.display_palette import ACCENT, BUDDY_EYE


class WaitBuddyPainter:
    """Yellow face used while the salon is preparing and no guide is chosen."""

    def draw(self, surface: pygame.Surface, cx: int, cy: int, now_ms: int) -> None:
        """Blit the buddy centered on the given point."""
        bob = int(6 * math.sin(now_ms / 140.0))
        width = 120
        height = 88
        left = cx - width // 2
        top = cy - height // 2 + bob
        pygame.draw.rect(
            surface,
            ACCENT,
            (left, top, width, height),
            border_radius=36,
        )
        blink = (now_ms // 1200) % 2 == 1 and (now_ms % 1200) < 140
        eye_h = 4 if blink else 18
        eye_y = top + 34 + (18 - eye_h) // 2
        pygame.draw.ellipse(surface, BUDDY_EYE, (left + 34, eye_y, 14, eye_h))
        pygame.draw.ellipse(surface, BUDDY_EYE, (left + 72, eye_y, 14, eye_h))
