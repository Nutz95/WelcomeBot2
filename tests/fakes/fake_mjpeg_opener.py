"""Queue of fake MJPEG streams for reconnect tests."""

from tests.fakes.fake_mjpeg_stream import FakeMjpegStream
from welcomebot.i_mjpeg_stream import IMjpegStream


class FakeMjpegOpener:
    """Hand out prepared streams and count open attempts."""

    def __init__(self, streams: list[FakeMjpegStream], faults: int = 0) -> None:
        self._streams = list(streams)
        self._faults = faults
        self.opens = 0

    def open(self, url: str, timeout_sec: float) -> IMjpegStream:
        """Return the next stream, or fail when a fault remains or the queue is empty."""
        self.opens += 1
        if self._faults > 0:
            self._faults -= 1
            raise OSError("fake camera stream failed")
        if not self._streams:
            raise OSError("no fake camera stream")
        return self._streams.pop(0)
