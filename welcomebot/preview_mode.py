"""Camera versus silhouette preview selected by the visitor flow."""

from enum import Enum


class PreviewMode(Enum):
    """Flow preview: live MJPEG with wire bones, or a filled pose figure."""

    silhouette = "silhouette"
    camera = "camera"
