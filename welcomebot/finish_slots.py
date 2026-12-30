"""Finish panel and restart chip rectangles under the prompt."""

from dataclasses import dataclass

from welcomebot.screen_rect import ScreenRect


@dataclass(frozen=True)
class FinishSlots:
    """Map area above the restart chip on the finish screen."""

    panel: ScreenRect
    choices: ScreenRect
