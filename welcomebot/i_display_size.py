"""Read the live display resolution."""

from typing import Protocol

from welcomebot.screen_size import ScreenSize


class IDisplaySize(Protocol):
    """Current desktop or HDMI mode."""

    def current(self) -> ScreenSize:
        """Return the active display size."""
