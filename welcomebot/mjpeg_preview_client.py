"""Read a MaixCam MJPEG HTTP stream and keep the latest JPEG."""

import threading

from welcomebot.i_mjpeg_opener import IMjpegOpener
from welcomebot.i_mjpeg_stream import IMjpegStream
from welcomebot.i_sleeper import ISleeper
from welcomebot.mjpeg_frame_parser import MjpegFrameParser
from welcomebot.preview_sample import PreviewSample

_READ_SIZE = 65536
_RETRY_SEC = 1.0
_READ_TIMEOUT_SEC = 4.0


class MjpegPreviewClient:
    """Daemon reader: reconnect on failure, publish one JPEG at a time."""

    def __init__(self, url: str, opener: IMjpegOpener, sleeper: ISleeper) -> None:
        self._url = url
        self._opener = opener
        self._sleeper = sleeper
        self._jpeg: bytes | None = None
        self._generation = 0
        self._stop = False
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self._stream: IMjpegStream | None = None
        self._parser = MjpegFrameParser()

    def start(self) -> None:
        """Open the stream thread."""
        if self._thread is not None:
            return
        self._stop = False
        self._thread = threading.Thread(target=self._run, name="mjpeg-preview", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the stream thread and close the HTTP body."""
        self._stop = True
        self._close_stream()
        thread = self._thread
        if thread is not None:
            thread.join(timeout=_READ_TIMEOUT_SEC + 0.5)
        self._thread = None

    def latest(self) -> PreviewSample:
        """Most recent complete JPEG and its generation, read together."""
        with self._lock:
            return PreviewSample(jpeg=self._jpeg, generation=self._generation)

    def _run(self) -> None:
        while not self._stop:
            try:
                self._read_stream()
            except (TimeoutError, OSError):
                pass
            if not self._stop:
                self._sleeper.sleep(_RETRY_SEC)

    def _read_stream(self) -> None:
        stream = self._opener.open(self._url, _READ_TIMEOUT_SEC)
        self._stream = stream
        try:
            buffer = bytearray()
            while not self._stop:
                chunk = stream.read1(_READ_SIZE)
                if not chunk:
                    return
                buffer.extend(chunk)
                jpeg = self._parser.ingest(buffer)
                if jpeg is not None:
                    self._publish(jpeg)
        finally:
            self._close_stream()

    def _publish(self, jpeg: bytes) -> None:
        with self._lock:
            self._jpeg = jpeg
            self._generation += 1

    def _close_stream(self) -> None:
        stream = self._stream
        self._stream = None
        if stream is None:
            return
        try:
            stream.close()
        except OSError:
            return
