"""Width and height of a display or window."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScreenSize:
    """Pixel size with both sides at least one."""

    width: int
    height: int
