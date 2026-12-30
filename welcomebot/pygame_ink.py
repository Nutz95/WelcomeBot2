"""Pygame draw adapter. Typed colors and points stop at this boundary."""

import pygame

from welcomebot.rgb_color import RgbColor
from welcomebot.screen_point import ScreenPoint
from welcomebot.screen_rect import ScreenRect


def pygame_color(color: RgbColor) -> pygame.Color:
    """Build a pygame color from typed channels."""
    return pygame.Color(color.red, color.green, color.blue, color.alpha)


def fill(surface: pygame.Surface, color: RgbColor) -> None:
    """Fill a whole surface."""
    surface.fill(pygame_color(color))


def fill_rect(
    surface: pygame.Surface,
    rect: ScreenRect,
    color: RgbColor,
    radius: int = 0,
) -> None:
    """Fill a rectangle, optionally rounded."""
    pygame.draw.rect(surface, pygame_color(color), _box(rect), border_radius=radius)


def stroke_rect(
    surface: pygame.Surface,
    rect: ScreenRect,
    color: RgbColor,
    width: int,
    radius: int = 0,
) -> None:
    """Stroke a rectangle."""
    pygame.draw.rect(surface, pygame_color(color), _box(rect), width, border_radius=radius)


def circle(
    surface: pygame.Surface,
    center: ScreenPoint,
    radius: int,
    color: RgbColor,
    width: int = 0,
) -> None:
    """Fill or stroke a circle."""
    pygame.draw.circle(surface, pygame_color(color), (center.x, center.y), radius, width)


def ellipse(surface: pygame.Surface, rect: ScreenRect, color: RgbColor) -> None:
    """Fill an ellipse, used for the wait buddy eyes."""
    pygame.draw.ellipse(surface, pygame_color(color), _box(rect))


def line(
    surface: pygame.Surface,
    start: ScreenPoint,
    end: ScreenPoint,
    color: RgbColor,
    width: int,
) -> None:
    """Draw a straight bone or needle edge."""
    pygame.draw.line(
        surface,
        pygame_color(color),
        (start.x, start.y),
        (end.x, end.y),
        width,
    )


def polygon(
    surface: pygame.Surface,
    points: list[ScreenPoint],
    color: RgbColor,
    width: int = 0,
) -> None:
    """Fill or stroke a polygon from typed points."""
    pygame.draw.polygon(
        surface,
        pygame_color(color),
        [(point.x, point.y) for point in points],
        width,
    )


def arc(
    surface: pygame.Surface,
    rect: ScreenRect,
    color: RgbColor,
    start: float,
    end: float,
    width: int,
) -> None:
    """Stroke an arc used by the dwell ring."""
    pygame.draw.arc(surface, pygame_color(color), _box(rect), start, end, width)


def blit(surface: pygame.Surface, image: pygame.Surface, point: ScreenPoint) -> None:
    """Blit an image at a typed origin."""
    surface.blit(image, (point.x, point.y))


def render(font: pygame.font.Font, text: str, color: RgbColor) -> pygame.Surface:
    """Rasterize one line of text."""
    return font.render(text, True, pygame_color(color))


def _box(rect: ScreenRect) -> pygame.Rect:
    return pygame.Rect(rect.x, rect.y, rect.width, rect.height)
