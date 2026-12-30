"""Latest camera JPEG for the native kiosk preview."""

from typing import Protocol

from welcomebot.preview_sample import PreviewSample


class IPreviewSource(Protocol):
    """Latest preview JPEG used by the 2D window."""

    def start(self) -> None:
        """Start producing preview samples."""

    def stop(self) -> None:
        """Stop producing preview samples."""

    def latest(self) -> PreviewSample:
        """Most recent complete JPEG and the generation that produced it."""
