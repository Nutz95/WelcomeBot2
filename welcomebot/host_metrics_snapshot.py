"""Typed host metrics sample before JSON encoding."""

import json
from dataclasses import dataclass

from welcomebot.host_metrics_payload import HostMetricsPayload
from welcomebot.host_process_payload import HostProcessPayload
from welcomebot.host_process_sample import HostProcessSample


@dataclass(frozen=True)
class HostMetricsSnapshot:
    """CPU, RAM, thermals, GPU clocks, and watched processes."""

    ts_ms: int
    mode: str
    cpu_percent: float
    ram_used_mb: float
    ram_total_mb: float
    temp_c: float
    throttled: str
    arm_mhz: float
    core_mhz: float
    gpu_mem_mb: float
    arm_mem_mb: float
    processes: list[HostProcessSample]

    def __post_init__(self) -> None:
        object.__setattr__(self, "processes", list(self.processes))

    def to_payload(self) -> HostMetricsPayload:
        """Build the MQTT JSON object."""
        processes: list[HostProcessPayload] = [
            {
                "name": item.name,
                "cpu_percent": item.cpu_percent,
                "rss_mb": item.rss_mb,
            }
            for item in self.processes
        ]
        return {
            "ts_ms": self.ts_ms,
            "mode": self.mode,
            "cpu_percent": self.cpu_percent,
            "ram_used_mb": self.ram_used_mb,
            "ram_total_mb": self.ram_total_mb,
            "temp_c": self.temp_c,
            "throttled": self.throttled,
            "arm_mhz": self.arm_mhz,
            "core_mhz": self.core_mhz,
            "gpu_mem_mb": self.gpu_mem_mb,
            "arm_mem_mb": self.arm_mem_mb,
            "processes": processes,
        }

    def to_json(self) -> str:
        """Encode the MQTT payload."""
        return json.dumps(self.to_payload(), ensure_ascii=False)
