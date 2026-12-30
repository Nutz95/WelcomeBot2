"""In-memory MJPEG body that yields prepared chunks."""


class FakeMjpegStream:
    """Return queued chunks, then an empty read."""

    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = list(chunks)
        self.closed = False

    def read1(self, size: int) -> bytes:
        """Return the next chunk, or empty when the fake stream ends."""
        if not self._chunks:
            return b""
        chunk = self._chunks.pop(0)
        return chunk[:size]

    def close(self) -> None:
        """Mark the fake body closed."""
        self.closed = True
