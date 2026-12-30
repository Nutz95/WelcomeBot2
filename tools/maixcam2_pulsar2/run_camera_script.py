"""Copy a camera shell script over SSH and run it."""

from pathlib import Path
import subprocess
import sys as py_sys

from camera_ssh import load_camera_ssh, ssh_options


def main() -> None:
    """scp one .sh to /root/tmp and bash it on MaixCAM2."""
    if len(py_sys.argv) != 2:
        raise SystemExit("usage: run_camera_script.py script.sh")
    local = Path(py_sys.argv[1]).resolve()
    if not local.is_file():
        raise SystemExit(f"missing {local}")
    target = load_camera_ssh()
    flags = ssh_options(target)
    dest = "/root/tmp/" + local.name
    _run(["ssh", *flags, target.remote, "mkdir -p /root/tmp"])
    _run(["scp", *flags, str(local), target.remote + ":" + dest])
    _run(["ssh", *flags, target.remote, "sed -i 's/\\r$//' " + dest + "; bash " + dest])


def _run(command: list[str]) -> None:
    completed = subprocess.run(command, check=False)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
