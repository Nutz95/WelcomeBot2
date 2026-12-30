"""Pick the camera reader or a silent source from the flow preview mode."""

from welcomebot.i_preview_source import IPreviewSource
from welcomebot.mjpeg_preview_client import MjpegPreviewClient
from welcomebot.null_preview_source import NullPreviewSource
from welcomebot.preview_mode import PreviewMode
from welcomebot.system_sleeper import SystemSleeper
from welcomebot.urllib_mjpeg_opener import UrllibMjpegOpener


def open_preview_source(preview_mode: PreviewMode, cam_stream_url: str) -> IPreviewSource:
    """Open MJPEG only when the flow asks for the camera preview."""
    if preview_mode == PreviewMode.camera:
        return MjpegPreviewClient(cam_stream_url, UrllibMjpegOpener(), SystemSleeper())
    if preview_mode == PreviewMode.silhouette:
        return NullPreviewSource()
    raise ValueError("preview_mode must be silhouette or camera")
