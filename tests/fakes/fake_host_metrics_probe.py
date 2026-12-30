"""Deterministic metrics probe for unit tests."""

from welcomebot.host_metrics_snapshot import HostMetricsSnapshot
from welcomebot.host_process_sample import HostProcessSample


class FakeHostMetricsProbe:
    """Return a fixed sample and remember the last requested mode."""

    def __init__(self) -> None:
        self.last_mode = ""

    def sample(self, mode: str) -> HostMetricsSnapshot:
        """Build a stable payload the tests can assert."""
        self.last_mode = mode
        return HostMetricsSnapshot(
            ts_ms=1,
            mode=mode,
            cpu_percent=12.5,
            ram_used_mb=400.0,
            ram_total_mb=1024.0,
            temp_c=51.0,
            throttled="0x0",
            arm_mhz=1200.0,
            core_mhz=400.0,
            gpu_mem_mb=128.0,
            arm_mem_mb=896.0,
            processes=[
                HostProcessSample(name="chromium", cpu_percent=40.0, rss_mb=280.0),
            ],
        )
