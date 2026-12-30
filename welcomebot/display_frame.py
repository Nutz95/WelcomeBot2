"""Physical framebuffer versus the logical drawing surface."""

from dataclasses import dataclass

from welcomebot.display_orientation import DisplayOrientation


@dataclass(frozen=True)
class DisplayFrame:
    """Sizes and pygame rotation that maps logical pixels onto the screen."""

    physical_width: int
    physical_height: int
    logical_width: int
    logical_height: int
    rotate_deg: int
    orientation: DisplayOrientation
