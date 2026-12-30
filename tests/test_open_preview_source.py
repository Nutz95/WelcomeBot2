"""Preview source follows the flow camera versus silhouette flag."""

from welcomebot.mjpeg_preview_client import MjpegPreviewClient
from welcomebot.null_preview_source import NullPreviewSource
from welcomebot.open_preview_source import open_preview_source
from welcomebot.preview_mode import PreviewMode


def test_camera_mode_opens_the_mjpeg_client() -> None:
    source = open_preview_source(PreviewMode.camera, "http://cam.example/stream")
    assert isinstance(source, MjpegPreviewClient)


def test_silhouette_mode_stays_silent() -> None:
    source = open_preview_source(PreviewMode.silhouette, "http://cam.example/stream")
    assert isinstance(source, NullPreviewSource)
    source.start()
    sample = source.latest()
    assert sample.jpeg is None
    assert sample.generation == 0
    source.stop()
