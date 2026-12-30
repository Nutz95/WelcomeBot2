"""One watched process in a host metrics sample."""

from dataclasses import dataclass


@dataclass(frozen=True)
class HostProcessSample:
    """CPU share and resident memory for a named process group."""

    name: str
    cpu_percent: float
    rss_mb: float
