"""Fallback present path using pygame software rotation and display.flip."""

import pygame

from welcomebot.display_frame import DisplayFrame
from welcomebot.display_frame_builder import build_display_frame
from welcomebot.i_display_size import IDisplaySize


class SoftwareFramePresenter:
    """CPU rotate and flip, used when the SDL2 renderer cannot start."""

    def __init__(self, display_size: IDisplaySize) -> None:
        self._display_size = display_size
        self._screen: pygame.Surface | None = None

    def open(self, fullscreen: bool, orientation_raw: str) -> DisplayFrame:
        """Open a software pygame window at the live display size."""
        pygame.init()
        if fullscreen:
            self._screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            size = self._display_size.current()
            self._screen = pygame.display.set_mode((size.width, size.height), pygame.RESIZABLE)
        pygame.display.set_caption("WelcomeBot")
        return self.current_frame(orientation_raw)

    def current_frame(self, orientation_raw: str) -> DisplayFrame:
        """Rebuild the display frame from the live window size."""
        screen = self._screen
        if screen is None:
            return build_display_frame(1, 1, orientation_raw)
        return build_display_frame(screen.get_width(), screen.get_height(), orientation_raw)

    def present(self, logical: pygame.Surface, frame: DisplayFrame) -> None:
        """Rotate in software when needed, then flip the window."""
        screen = self._screen
        if screen is None:
            return
        present = logical
        if frame.rotate_deg != 0:
            present = pygame.transform.rotate(logical, frame.rotate_deg)
        screen.blit(present, (0, 0))
        pygame.display.flip()

    def close(self) -> None:
        """Close the software window."""
        self._screen = None
        pygame.quit()
