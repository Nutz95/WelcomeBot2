"""Copy camera helper files and run one remote shell script."""

from pathlib import Path
import subprocess
import sys as py_sys

from camera_ssh import load_camera_ssh, ssh_options


def main() -> None:
    """scp listed files into /root/welcomebot-cam2-llm and bash the last .sh."""
    if len(py_sys.argv) < 3:
        raise SystemExit("usage: run_camera_files.py file [file...] script.sh")
    repo = Path(__file__).resolve().parents[2]
    source = repo / "maixcam" / "cam2_llm"
    names = py_sys.argv[1:]
    script = names[-1]
    if not script.endswith(".sh"):
        raise SystemExit("last argument must be a .sh file")
    target = load_camera_ssh()
    flags = ssh_options(target)
    for name in names:
        local = source / name
        if not local.is_file():
            local = Path(name)
        _run(["scp", *flags, str(local), target.remote + ":/root/welcomebot-cam2-llm/" + Path(name).name])
    remote_names = " ".join("/root/welcomebot-cam2-llm/" + Path(name).name for name in names)
    remote_script = "/root/welcomebot-cam2-llm/" + Path(script).name
    _run(["ssh", *flags, target.remote, "sed -i 's/\\r$//' " + remote_names + "; bash " + remote_script])


def _run(command: list[str]) -> None:
    completed = subprocess.run(command, check=False)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
