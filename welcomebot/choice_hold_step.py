"""One dwell-timer sample for the native choice gauge."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChoiceHoldStep:
    """Progress and lock after one note()."""

    progress: float
    holding_zone: int
    locked_zone: int
    just_locked: bool
