"""Fallback metrics probe when /proc is missing (Windows development)."""

import time

from welcomebot.host_metrics_snapshot import HostMetricsSnapshot


class PortableHostMetricsProbe:
    """Publish timestamps and mode. Hardware sensors stay unavailable."""

    def sample(self, mode: str) -> HostMetricsSnapshot:
        """Return a portable sample with sentinel hardware fields."""
        return HostMetricsSnapshot(
            ts_ms=int(time.time() * 1000),
            mode=mode,
            cpu_percent=-1.0,
            ram_used_mb=-1.0,
            ram_total_mb=-1.0,
            temp_c=-1.0,
            throttled="",
            arm_mhz=-1.0,
            core_mhz=-1.0,
            gpu_mem_mb=-1.0,
            arm_mem_mb=-1.0,
            processes=[],
        )
