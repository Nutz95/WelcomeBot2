"""Phases of one visitor session."""

from enum import Enum


class SessionPhase(str, Enum):
    """Where the kiosk is inside the visit."""

    preparing = "preparing"
    guide = "guide"
    thinking = "thinking"
    ask = "ask"
    finish = "finish"
    error = "error"
