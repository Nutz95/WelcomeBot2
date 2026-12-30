"""HDMI transform used so the GPU presenter can rotate a portrait frame."""

from typing import Protocol


class IOutputLayout(Protocol):
    """Force HDMI back to the native landscape transform, then restore it."""

    def apply(self) -> None:
        """Keep HDMI unrotated so portrait frames are rotated at present time."""

    def restore(self) -> None:
        """Return HDMI to the transform saved before apply."""
