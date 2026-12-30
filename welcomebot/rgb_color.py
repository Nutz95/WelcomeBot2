"""RGB or RGBA color used by the native kiosk."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RgbColor:
    """Integer channels in 0..255. Alpha 255 is fully opaque."""

    red: int
    green: int
    blue: int
    alpha: int = 255

    def with_alpha(self, alpha: int) -> "RgbColor":
        """Return the same hue with a new alpha."""
        return RgbColor(self.red, self.green, self.blue, alpha)
