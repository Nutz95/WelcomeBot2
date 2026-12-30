"""Clocks, throttle flags, and split memory from vcgencmd."""

from dataclasses import dataclass


@dataclass(frozen=True)
class VcgencmdSample:
    """Raspberry Pi firmware readings. Missing tools yield -1 or empty text."""

    throttled: str
    arm_mhz: float
    core_mhz: float
    gpu_mem_mb: float
    arm_mem_mb: float
    temp_c: float
