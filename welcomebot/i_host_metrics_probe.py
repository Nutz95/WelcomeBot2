"""Port that samples host CPU, RAM, GPU, and watched processes."""

from typing import Protocol

from welcomebot.host_metrics_snapshot import HostMetricsSnapshot


class IHostMetricsProbe(Protocol):
    """Read one metrics sample for the given UI mode."""

    def sample(self, mode: str) -> HostMetricsSnapshot:
        """Return the current host metrics."""
        ...
