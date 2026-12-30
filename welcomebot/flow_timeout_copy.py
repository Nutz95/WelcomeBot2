"""Countdown bar captions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowTimeoutCopy:
    """Labels for the reading timer and the idle restart timer."""

    reading_label: str
    idle_label: str
