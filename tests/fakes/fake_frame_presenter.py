"""Window stand-in that records presented logical surfaces."""

import pygame

from welcomebot.display_frame import DisplayFrame
from welcomebot.display_frame_builder import build_display_frame


class FakeFramePresenter:
    """Serve a fixed framebuffer and count presents."""

    def __init__(
        self,
        width: int = 1280,
        height: int = 720,
        fail_open: bool = False,
    ) -> None:
        self._width = width
        self._height = height
        self._fail_open = fail_open
        self.presents = 0
        self.closed = False
        self.opened = False

    def open(self, fullscreen: bool, orientation_raw: str) -> DisplayFrame:
        """Return the frame for the configured size, or fail like SDL."""
        if self._fail_open:
            raise pygame.error("gpu open failed")
        self.opened = True
        return self.current_frame(orientation_raw)

    def current_frame(self, orientation_raw: str) -> DisplayFrame:
        """Rebuild the display frame from the fake window size."""
        return build_display_frame(self._width, self._height, orientation_raw)

    def present(self, logical: pygame.Surface, frame: DisplayFrame) -> None:
        """Count one present without opening a window."""
        self.presents += 1

    def close(self) -> None:
        """Mark the fake window closed."""
        self.closed = True
