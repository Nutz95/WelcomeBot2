"""Readable MJPEG HTTP body."""

from typing import Protocol


class IMjpegStream(Protocol):
    """One open camera stream that yields JPEG-bearing chunks."""

    def read1(self, size: int) -> bytes:
        """Read up to `size` bytes, or empty when the stream ends."""

    def close(self) -> None:
        """Close the HTTP body."""
