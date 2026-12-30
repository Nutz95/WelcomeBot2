"""Integer pixel on the logical kiosk surface."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScreenPoint:
    """X grows right, Y grows down."""

    x: int
    y: int
