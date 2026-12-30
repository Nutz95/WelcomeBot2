"""Preview source used when the flow asks for a silhouette only."""

from welcomebot.preview_sample import PreviewSample


class NullPreviewSource:
    """Never opens the camera stream. The painter draws the pose figure."""

    def start(self) -> None:
        """No stream to open."""
        return

    def stop(self) -> None:
        """No stream to close."""
        return

    def latest(self) -> PreviewSample:
        """No JPEG is available in silhouette mode."""
        return PreviewSample(jpeg=None, generation=0)
