"""Try the GPU presenter, then fall back to software rotation."""

import pygame

from welcomebot.display_frame import DisplayFrame
from welcomebot.i_frame_presenter import IFramePresenter


class FallbackFramePresenter:
    """Open the GPU presenter when it starts; otherwise use software."""

    def __init__(self, gpu: IFramePresenter, software: IFramePresenter) -> None:
        self._gpu = gpu
        self._software = software
        self._inner: IFramePresenter | None = None

    def open(self, fullscreen: bool, orientation_raw: str) -> DisplayFrame:
        """Create the first presenter that can open a window."""
        try:
            frame = self._gpu.open(fullscreen, orientation_raw)
        except pygame.error:
            self._gpu.close()
            self._inner = self._software
            return self._software.open(fullscreen, orientation_raw)
        self._inner = self._gpu
        return frame

    def current_frame(self, orientation_raw: str) -> DisplayFrame:
        """Rebuild the display frame from the live window size."""
        return self._require().current_frame(orientation_raw)

    def present(self, logical: pygame.Surface, frame: DisplayFrame) -> None:
        """Show the logical surface through the opened presenter."""
        self._require().present(logical, frame)

    def close(self) -> None:
        """Close whichever presenter was opened."""
        inner = self._inner
        self._inner = None
        if inner is not None:
            inner.close()

    def _require(self) -> IFramePresenter:
        inner = self._inner
        if inner is None:
            raise RuntimeError("presenter is not open")
        return inner
