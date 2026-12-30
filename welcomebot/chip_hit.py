"""Clickable chip rectangle produced by the native painter."""

from dataclasses import dataclass

from welcomebot.screen_rect import ScreenRect


@dataclass(frozen=True)
class ChipHit:
    """Zone number and hit box of one visible choice chip."""

    zone: int
    rect: ScreenRect
