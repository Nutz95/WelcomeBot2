"""Compare a pygame pixel to a typed kiosk color."""

import pygame

from welcomebot.rgb_color import RgbColor


def pixel_matches(pixel: pygame.Color, color: RgbColor) -> bool:
    """True when the sampled RGB channels match the palette color."""
    return pixel.r == color.red and pixel.g == color.green and pixel.b == color.blue
