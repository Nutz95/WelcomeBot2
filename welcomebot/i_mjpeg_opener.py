"""Open a camera MJPEG HTTP stream."""

from typing import Protocol

from welcomebot.i_mjpeg_stream import IMjpegStream


class IMjpegOpener(Protocol):
    """Create one stream body for a camera URL."""

    def open(self, url: str, timeout_sec: float) -> IMjpegStream:
        """Open the stream or raise when the camera cannot be reached."""
