"""Axis-aligned rectangle in logical kiosk pixels."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScreenRect:
    """Top-left origin rectangle used by the native layout."""

    x: int
    y: int
    width: int
    height: int

    def contains(self, px: int, py: int) -> bool:
        """True when the point sits inside this rectangle."""
        return self.x <= px < self.x + self.width and self.y <= py < self.y + self.height
