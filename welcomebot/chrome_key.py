"""Chrome cache identity for one native kiosk visit frame."""

from dataclasses import dataclass

from welcomebot.session_view_state import SessionViewState


@dataclass(frozen=True)
class ChromeKey:
    """Visit copy, chips, hold, size, guide, and lamp."""

    view: SessionViewState
    hold_progress: int
    holding_zone: int
    aim_zone: int
    width: int
    height: int
    lamp: str
