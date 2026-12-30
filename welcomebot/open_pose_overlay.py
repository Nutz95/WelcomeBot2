"""Pick the camera wire overlay or the filled silhouette."""

from welcomebot.i_pose_overlay import IPoseOverlay
from welcomebot.preview_mode import PreviewMode
from welcomebot.silhouette_painter import SilhouettePainter
from welcomebot.wire_skeleton_painter import WireSkeletonPainter


def open_pose_overlay(preview_mode: PreviewMode) -> IPoseOverlay:
    """Return the overlay that matches the flow preview mode."""
    if preview_mode == PreviewMode.camera:
        return WireSkeletonPainter()
    if preview_mode == PreviewMode.silhouette:
        return SilhouettePainter()
    raise ValueError("preview_mode must be silhouette or camera")
