"""JSON object published on the host metrics topic."""

from typing import TypedDict

from welcomebot.host_process_payload import HostProcessPayload


class HostMetricsPayload(TypedDict):
    """Compact Pi / host sample. Missing sensors stay empty strings or -1."""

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
    processes: list[HostProcessPayload]
