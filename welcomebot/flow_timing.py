"""Visitor-flow durations in seconds and the poll period."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowTiming:
    """Idle restart, finish read, thinking floor, setup retry, and poll."""

    session_idle_sec: float
    finish_read_sec: float
    thinking_min_sec: float
    setup_retry_sec: float
    session_poll_ms: int
