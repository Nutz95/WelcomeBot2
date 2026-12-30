"""Read Linux /proc CPU, RAM, temperature, and process stats."""

from pathlib import Path

from welcomebot.cpu_tick_sample import CpuTickSample
from welcomebot.host_process_sample import HostProcessSample
from welcomebot.linux_proc_sample import LinuxProcSample
from welcomebot.ram_sample import RamSample
from welcomebot.watched_process_group import WatchedProcessGroup

_WATCHED = [
    WatchedProcessGroup(name="chromium", needles=["chromium", "chromium-browser"]),
    WatchedProcessGroup(name="uvicorn", needles=["uvicorn"]),
    WatchedProcessGroup(name="kiosk", needles=["welcomebot.kiosk_main"]),
    WatchedProcessGroup(name="mosquitto", needles=["mosquitto"]),
    WatchedProcessGroup(
        name="compositor",
        needles=["labwc", "wayfire", "Xorg", "lxsession", "mutter"],
    ),
]


class LinuxProcReader:
    """Sample /proc. The first CPU read reports 0 until a delta exists."""

    def __init__(self) -> None:
        self._prev_cpu: CpuTickSample | None = None
        self._prev_proc: dict[int, int] = {}
        self._prev_total = 0

    def cpu_percent(self) -> float:
        """Return busy CPU percent since the previous sample."""
        current = self._cpu_ticks()
        previous = self._prev_cpu
        self._prev_cpu = current
        if previous is None:
            return 0.0
        total_delta = current.total - previous.total
        idle_delta = current.idle - previous.idle
        if total_delta <= 0:
            return 0.0
        busy = 1.0 - (idle_delta / total_delta)
        return round(max(0.0, min(100.0, busy * 100.0)), 1)

    def ram(self) -> RamSample:
        """Read MemTotal and MemAvailable from /proc/meminfo."""
        values: dict[str, int] = {}
        path = Path("/proc/meminfo")
        if not path.is_file():
            return RamSample(used_mb=-1.0, total_mb=-1.0)
        for line in path.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) < 2:
                continue
            key = parts[0].rstrip(":")
            if key in {"MemTotal", "MemAvailable"}:
                values[key] = int(parts[1])
        total_kb = values.get("MemTotal", 0)
        avail_kb = values.get("MemAvailable", 0)
        total_mb = round(total_kb / 1024.0, 1)
        used_mb = round((total_kb - avail_kb) / 1024.0, 1)
        return RamSample(used_mb=used_mb, total_mb=total_mb)

    def temp_c(self) -> float:
        """Read the first thermal zone, or -1 when missing."""
        path = Path("/sys/class/thermal/thermal_zone0/temp")
        if not path.is_file():
            return -1.0
        try:
            return round(int(path.read_text(encoding="utf-8").strip()) / 1000.0, 1)
        except ValueError:
            return -1.0

    def processes(self) -> list[HostProcessSample]:
        """Aggregate watched process groups by CPU and RSS."""
        ticks = self._cpu_ticks()
        total_delta = ticks.total - self._prev_total if self._prev_total else 0
        grouped_ticks: dict[str, int] = {group.name: 0 for group in _WATCHED}
        grouped_rss: dict[str, float] = {group.name: 0.0 for group in _WATCHED}
        current_proc: dict[int, int] = {}
        proc_root = Path("/proc")
        if proc_root.is_dir():
            self._scan(proc_root, grouped_ticks, grouped_rss, current_proc)
        self._prev_proc = current_proc
        self._prev_total = ticks.total
        return self._pack(grouped_ticks, grouped_rss, total_delta)

    def _scan(
        self,
        proc_root: Path,
        grouped_ticks: dict[str, int],
        grouped_rss: dict[str, float],
        current_proc: dict[int, int],
    ) -> None:
        for entry in proc_root.iterdir():
            if not entry.name.isdigit():
                continue
            pid = int(entry.name)
            sample = self._one_process(entry)
            if sample is None:
                continue
            current_proc[pid] = sample.ticks
            group = self._group_name(sample.cmdline)
            if group == "":
                continue
            previous = self._prev_proc.get(pid, sample.ticks)
            grouped_ticks[group] += max(0, sample.ticks - previous)
            grouped_rss[group] += sample.rss_mb

    def _pack(
        self,
        grouped_ticks: dict[str, int],
        grouped_rss: dict[str, float],
        total_delta: int,
    ) -> list[HostProcessSample]:
        results: list[HostProcessSample] = []
        for group in _WATCHED:
            cpu = 0.0
            if total_delta > 0:
                cpu = round((grouped_ticks[group.name] / total_delta) * 100.0, 1)
            results.append(
                HostProcessSample(
                    name=group.name,
                    cpu_percent=cpu,
                    rss_mb=round(grouped_rss[group.name], 1),
                )
            )
        return results

    def _cpu_ticks(self) -> CpuTickSample:
        path = Path("/proc/stat")
        if not path.is_file():
            return CpuTickSample(idle=0, total=0)
        first = path.read_text(encoding="utf-8").splitlines()[0]
        parts = first.split()
        values = [int(item) for item in parts[1:]]
        idle = values[3] + (values[4] if len(values) > 4 else 0)
        return CpuTickSample(idle=idle, total=sum(values))

    def _one_process(self, entry: Path) -> LinuxProcSample | None:
        cmdline_path = entry / "cmdline"
        stat_path = entry / "stat"
        status_path = entry / "status"
        try:
            cmdline = cmdline_path.read_bytes().replace(b"\x00", b" ").decode("utf-8", "replace")
            stat = stat_path.read_text(encoding="utf-8")
            status = status_path.read_text(encoding="utf-8")
        except OSError:
            return None
        return LinuxProcSample(
            cmdline=cmdline,
            ticks=self._stat_ticks(stat),
            rss_mb=self._status_rss_mb(status),
        )

    def _stat_ticks(self, stat: str) -> int:
        close = stat.rfind(")")
        if close < 0:
            return 0
        parts = stat[close + 2 :].split()
        if len(parts) < 13:
            return 0
        return int(parts[11]) + int(parts[12])

    def _status_rss_mb(self, status: str) -> float:
        for line in status.splitlines():
            if line.startswith("VmRSS:"):
                parts = line.split()
                if len(parts) >= 2:
                    return int(parts[1]) / 1024.0
        return 0.0

    def _group_name(self, cmdline: str) -> str:
        lowered = cmdline.lower()
        for group in _WATCHED:
            for needle in group.needles:
                if needle.lower() in lowered:
                    return group.name
        return ""
