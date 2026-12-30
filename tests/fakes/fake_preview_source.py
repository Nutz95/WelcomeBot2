"""In-memory preview source for kiosk tests."""

from welcomebot.preview_sample import PreviewSample


class FakePreviewSource:
    """Return a fixed JPEG payload and generation."""

    def __init__(self, jpeg: bytes | None = None) -> None:
        self._jpeg = jpeg
        self._generation = 0 if jpeg is None else 1
        self.started = False

    def start(self) -> None:
        """Mark the fake as started."""
        self.started = True

    def stop(self) -> None:
        """Mark the fake as stopped."""
        self.started = False

    def latest(self) -> PreviewSample:
        """Most recent complete JPEG and its generation, read together."""
        return PreviewSample(jpeg=self._jpeg, generation=self._generation)
