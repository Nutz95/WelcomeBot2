"""SSH host and key for MaixCAM2 tooling. Never defaults to a lab IP."""

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class CameraSsh:
    """Key path and root@host target for one MaixCAM2 SSH session."""

    key: Path
    host: str

    @property
    def remote(self) -> str:
        """scp/ssh destination user@host."""
        return "root@" + self.host


def load_camera_ssh() -> CameraSsh:
    """Read WELCOMEBOT_MAIXCAM2_WIFI_HOST and the local ed25519 key."""
    key = Path(os.environ.get("WELCOMEBOT_SSH_KEY_PATH", "")).expanduser()
    if str(key) == "" or not key.is_file():
        key = Path.home() / ".ssh" / "id_ed25519"
    host = os.environ.get("WELCOMEBOT_MAIXCAM2_WIFI_HOST", "").strip()
    if host == "":
        raise SystemExit("set WELCOMEBOT_MAIXCAM2_WIFI_HOST")
    return CameraSsh(key=key, host=host)


def ssh_options(target: CameraSsh) -> list[str]:
    """Batch SSH/SCP flags shared by the camera Python tools."""
    return [
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=8",
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-i",
        str(target.key),
    ]
