"""Immutable camera status shown on the MaixCAM2 screen."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GenerationView:
    """Phase label, live generation text, and the last error if any."""

    phase: str
    live_text: str
    detail: str
