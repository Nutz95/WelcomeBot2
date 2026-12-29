"""One sample of camera RAM, CMM, CPU, and NPU load."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ResourceSnapshot:
    """Used and total memory plus CPU and NPU percentages."""

    ram_used_mb: int
    ram_total_mb: int
    cmm_used_mb: int
    cmm_total_mb: int
    cpu_pct: int
    npu_pct: int
    npu_mhz: int
