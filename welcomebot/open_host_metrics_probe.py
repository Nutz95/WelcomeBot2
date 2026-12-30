"""Pick the Linux probe on the Pi, otherwise the portable fallback."""

from pathlib import Path

from welcomebot.i_host_metrics_probe import IHostMetricsProbe
from welcomebot.linux_host_metrics_probe import LinuxHostMetricsProbe
from welcomebot.linux_proc_reader import LinuxProcReader
from welcomebot.portable_host_metrics_probe import PortableHostMetricsProbe
from welcomebot.vcgencmd_reader import VcgencmdReader


def open_host_metrics_probe() -> IHostMetricsProbe:
    """Build the probe that matches the current operating system."""
    if Path("/proc/stat").is_file():
        return LinuxHostMetricsProbe(LinuxProcReader(), VcgencmdReader())
    return PortableHostMetricsProbe()
