"""Present a logical kiosk frame onto the physical window."""

from typing import Protocol

import pygame

from welcomebot.display_frame import DisplayFrame


class IFramePresenter(Protocol):
    """Open the kiosk window and blit or GPU-rotate each painted frame."""

    def open(self, fullscreen: bool, orientation_raw: str) -> DisplayFrame:
        """Create the window and return the current display frame."""

    def current_frame(self, orientation_raw: str) -> DisplayFrame:
        """Rebuild the display frame from the live window size."""

    def present(self, logical: pygame.Surface, frame: DisplayFrame) -> None:
        """Show the logical surface, rotating when the framebuffer is landscape."""

    def close(self) -> None:
        """Close the window."""
