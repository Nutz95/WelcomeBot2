"""Read Raspberry Pi firmware metrics through vcgencmd when present."""

import shutil
import subprocess

from welcomebot.vcgencmd_sample import VcgencmdSample


class VcgencmdReader:
    """Call vcgencmd. Missing binaries produce unavailable sentinels."""

    def read(self) -> VcgencmdSample:
        """Return clocks, throttle, memory split, and SoC temperature."""
        if shutil.which("vcgencmd") is None:
            return VcgencmdSample(
                throttled="",
                arm_mhz=-1.0,
                core_mhz=-1.0,
                gpu_mem_mb=-1.0,
                arm_mem_mb=-1.0,
                temp_c=-1.0,
            )
        return VcgencmdSample(
            throttled=self._text("get_throttled"),
            arm_mhz=self._clock_mhz("arm"),
            core_mhz=self._clock_mhz("core"),
            gpu_mem_mb=self._mem_mb("gpu"),
            arm_mem_mb=self._mem_mb("arm"),
            temp_c=self._temp_c(),
        )

    def _text(self, command: str) -> str:
        raw = self._run(command)
        if "=" in raw:
            return raw.split("=", 1)[1].strip()
        return raw.strip()

    def _clock_mhz(self, name: str) -> float:
        raw = self._text(f"measure_clock {name}")
        try:
            return round(float(raw) / 1_000_000.0, 1)
        except ValueError:
            return -1.0

    def _mem_mb(self, name: str) -> float:
        raw = self._text(f"get_mem {name}").upper().replace("M", "")
        try:
            return float(raw)
        except ValueError:
            return -1.0

    def _temp_c(self) -> float:
        raw = self._text("measure_temp").lower().replace("'c", "").replace("c", "")
        try:
            return float(raw)
        except ValueError:
            return -1.0

    def _run(self, command: str) -> str:
        parts = ["vcgencmd", *command.split()]
        try:
            completed = subprocess.run(
                parts,
                check=False,
                capture_output=True,
                text=True,
                timeout=1.0,
            )
        except (OSError, subprocess.TimeoutExpired):
            return ""
        if completed.returncode != 0:
            return ""
        return completed.stdout.strip()
