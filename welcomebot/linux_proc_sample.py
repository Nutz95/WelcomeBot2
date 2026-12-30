"""One /proc process sample used by the metrics reader."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LinuxProcSample:
    """Command line, CPU ticks, and resident memory for one pid."""

    cmdline: str
    ticks: int
    rss_mb: float
