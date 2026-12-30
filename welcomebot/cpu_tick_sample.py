"""Idle and total CPU ticks from /proc/stat."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CpuTickSample:
    """Cumulative idle and total jiffies."""

    idle: int
    total: int
