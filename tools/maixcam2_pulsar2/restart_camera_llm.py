"""Restart the camera LLM HTTP server and wait until /health is loaded."""

import subprocess
import sys as py_sys
import time
import urllib.request

from camera_ssh import load_camera_ssh, ssh_options


def main() -> None:
    """Run restart_server.sh on the camera, then poll /health."""
    if len(py_sys.argv) != 1:
        raise SystemExit("usage: restart_camera_llm.py")
    target = load_camera_ssh()
    subprocess.run(
        ["ssh", *ssh_options(target), target.remote, "bash /root/welcomebot-cam2-llm/restart_server.sh"],
        check=True,
    )
    deadline = time.monotonic() + 40
    health = "http://" + target.host + ":8001/health"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(health, timeout=3) as response:
                print(response.read().decode("utf-8"))
                return
        except OSError:
            time.sleep(1)
    raise SystemExit("camera health did not come back")


if __name__ == "__main__":
    main()
