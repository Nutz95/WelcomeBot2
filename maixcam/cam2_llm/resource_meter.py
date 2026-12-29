"""Read MaixCAM2 RAM, CMM, CPU, and NPU load for the status screen."""

from pathlib import Path

from maix import sys as maix_sys

from resource_snapshot import ResourceSnapshot

_NPU_ENABLE = Path("/proc/ax_proc/npu/enable")
_NPU_TOP = Path("/proc/ax_proc/npu/top")
_MB = 1024 * 1024


class ResourceMeter:
    """Cheap periodic samples. NPU top must stay enabled."""

    def __init__(self) -> None:
        self._enable_nputop()
        maix_sys.cpu_usage()

    def snapshot(self) -> ResourceSnapshot:
        """Return the latest memory and load figures."""
        info = maix_sys.memory_info()
        cpu = maix_sys.cpu_usage()
        freq = maix_sys.npu_freq()
        npu_hz = int(freq.get("npu0", 0))
        return ResourceSnapshot(
            ram_used_mb=_mb(info.get("used", 0)),
            ram_total_mb=_mb(info.get("total", 0)),
            cmm_used_mb=_mb(info.get("cmm_used", 0)),
            cmm_total_mb=_mb(info.get("cmm_total", 0)),
            cpu_pct=_pct(cpu.get("cpu", 0.0)),
            npu_pct=self._npu_pct(),
            npu_mhz=npu_hz // 1_000_000,
        )

    def _enable_nputop(self) -> None:
        try:
            _NPU_ENABLE.write_text("1\n", encoding="ascii")
        except OSError:
            return

    def _npu_pct(self) -> int:
        try:
            raw = _NPU_TOP.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return 0
        best = 0
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped.startswith("utilization:"):
                continue
            number = stripped.split(":", 1)[1].strip().rstrip("%")
            if number.isdigit():
                best = max(best, int(number))
        return best


def _mb(value: int) -> int:
    return max(0, value // _MB)


def _pct(value: float) -> int:
    clipped = max(0.0, min(100.0, value))
    return int(round(clipped))
