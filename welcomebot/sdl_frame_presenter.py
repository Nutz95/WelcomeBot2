"""GPU present path: upload the logical surface and rotate it as a texture."""

import pygame
from pygame._sdl2.video import Renderer, Texture, Window

from welcomebot.display_frame import DisplayFrame
from welcomebot.display_frame_builder import build_display_frame
from welcomebot.i_display_size import IDisplaySize


class SdlFramePresenter:
    """Fullscreen SDL2 renderer that rotates portrait frames on the GPU."""

    def __init__(self, display_size: IDisplaySize) -> None:
        self._display_size = display_size
        self._window: Window | None = None
        self._renderer: Renderer | None = None
        self._texture: Texture | None = None
        self._texture_width = 0
        self._texture_height = 0

    def open(self, fullscreen: bool, orientation_raw: str) -> DisplayFrame:
        """Create an accelerated fullscreen or windowed renderer."""
        pygame.init()
        pygame.font.init()
        size = self._display_size.current()
        self._window = Window("WelcomeBot", size=(size.width, size.height), fullscreen=fullscreen)
        self._renderer = Renderer(self._window, accelerated=1, vsync=False)
        return self.current_frame(orientation_raw)

    def current_frame(self, orientation_raw: str) -> DisplayFrame:
        """Rebuild the display frame from the live window size."""
        window = self._window
        if window is None:
            return build_display_frame(1, 1, orientation_raw)
        width, height = window.size
        return build_display_frame(width, height, orientation_raw)

    def present(self, logical: pygame.Surface, frame: DisplayFrame) -> None:
        """Upload the logical surface and draw it, rotating when asked."""
        renderer = self._renderer
        if renderer is None:
            return
        width = logical.get_width()
        height = logical.get_height()
        if (
            self._texture is None
            or self._texture_width != width
            or self._texture_height != height
        ):
            self._texture = Texture.from_surface(renderer, logical)
            self._texture_width = width
            self._texture_height = height
        else:
            self._texture.update(logical)
        renderer.clear()
        dest = self._dest_rect(frame)
        angle = self._angle(frame.rotate_deg)
        self._texture.draw(dstrect=dest, angle=angle)
        renderer.present()

    def close(self) -> None:
        """Destroy the SDL window."""
        window = self._window
        self._texture = None
        self._renderer = None
        self._window = None
        if window is not None:
            window.destroy()
        pygame.display.quit()

    def _dest_rect(self, frame: DisplayFrame) -> pygame.Rect:
        if frame.rotate_deg == 0:
            return pygame.Rect(0, 0, frame.physical_width, frame.physical_height)
        width = frame.logical_width
        height = frame.logical_height
        x = (frame.physical_width - width) // 2
        y = (frame.physical_height - height) // 2
        return pygame.Rect(x, y, width, height)

    def _angle(self, rotate_deg: int) -> float:
        if rotate_deg == -90:
            return 90.0
        if rotate_deg == 90:
            return -90.0
        return 0.0
