"""Draw a pose inside one preview rectangle."""

from typing import Protocol

import pygame

from welcomebot.gesture_snapshot import GestureSnapshot
from welcomebot.rgb_color import RgbColor
from welcomebot.screen_rect import ScreenRect


class IPoseOverlay(Protocol):
    """Paint a wire skeleton or a filled silhouette inside a fitted slot."""

    def draw(
        self,
        surface: pygame.Surface,
        rect: ScreenRect,
        pose: GestureSnapshot | None,
        color: RgbColor,
    ) -> None:
        """Draw the pose, or a rest figure when the overlay needs one."""
