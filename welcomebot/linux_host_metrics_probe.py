"""Host metrics probe backed by /proc and optional vcgencmd."""

import time

from welcomebot.host_metrics_snapshot import HostMetricsSnapshot
from welcomebot.linux_proc_reader import LinuxProcReader
from welcomebot.vcgencmd_reader import VcgencmdReader


class LinuxHostMetricsProbe:
    """Sample a Linux host, including Raspberry Pi firmware when present."""

    def __init__(self, proc: LinuxProcReader, firmware: VcgencmdReader) -> None:
        self._proc = proc
        self._firmware = firmware

    def sample(self, mode: str) -> HostMetricsSnapshot:
        """Return CPU, RAM, thermals, GPU clocks, and watched processes."""
        firmware = self._firmware.read()
        ram = self._proc.ram()
        temp = firmware.temp_c if firmware.temp_c >= 0 else self._proc.temp_c()
        return HostMetricsSnapshot(
            ts_ms=int(time.time() * 1000),
            mode=mode,
            cpu_percent=self._proc.cpu_percent(),
            ram_used_mb=ram.used_mb,
            ram_total_mb=ram.total_mb,
            temp_c=temp,
            throttled=firmware.throttled,
            arm_mhz=firmware.arm_mhz,
            core_mhz=firmware.core_mhz,
            gpu_mem_mb=firmware.gpu_mem_mb,
            arm_mem_mb=firmware.arm_mem_mb,
            processes=self._proc.processes(),
        )
