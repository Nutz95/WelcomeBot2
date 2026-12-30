"""Extract complete JPEG frames from an MJPEG byte buffer."""

_JPEG_START = b"\xff\xd8"
_JPEG_END = b"\xff\xd9"
_MAX_TAIL = 2_000_000


class MjpegFrameParser:
    """Keep the unfinished tail and return the newest complete JPEG."""

    def ingest(self, buffer: bytearray) -> bytes | None:
        """Publish complete frames from buffer and cap any leftover tail."""
        latest = self._take_frames(buffer)
        if len(buffer) > _MAX_TAIL:
            buffer.clear()
        return latest

    def _take_frames(self, buffer: bytearray) -> bytes | None:
        latest: bytes | None = None
        while True:
            start = buffer.find(_JPEG_START)
            if start < 0:
                buffer.clear()
                return latest
            if start > 0:
                del buffer[:start]
            end = buffer.find(_JPEG_END, 2)
            if end < 0:
                return latest
            latest = bytes(buffer[: end + 2])
            del buffer[: end + 2]
