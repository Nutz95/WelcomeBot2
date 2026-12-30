"""Read the active pygame display mode."""

import pygame

from welcomebot.screen_size import ScreenSize


class PygameDisplaySize:
    """Desktop or HDMI size reported by the video driver."""

    def current(self) -> ScreenSize:
        """Return the live mode. Raises when the driver reports an empty size."""
        if not pygame.display.get_init():
            pygame.display.init()
        info = pygame.display.Info()
        if info.current_w <= 0 or info.current_h <= 0:
            raise RuntimeError("display size is unavailable")
        return ScreenSize(info.current_w, info.current_h)
