"""Copy the camera LLM server files and restart the process."""

from pathlib import Path
import subprocess
import sys as py_sys

from camera_ssh import load_camera_ssh, ssh_options

_FILES = (
    "briefing_repair.py",
    "chat_request_parser.py",
    "chat_turn.py",
    "fitted_prompt.py",
    "generated_reply.py",
    "generation_board.py",
    "generation_listener.py",
    "generation_view.py",
    "health_payload.py",
    "json_object_text.py",
    "llm_http_handler.py",
    "llm_http_server.py",
    "main.py",
    "openai_chat_payload.py",
    "qwen_engine.py",
    "reply_repair.py",
    "resource_meter.py",
    "resource_snapshot.py",
    "restart_server.sh",
    "start_server.sh",
    "status_screen.py",
    "step_repair.py",
    "stop_launcher.sh",
    "token_budget.py",
)


def main() -> None:
    """scp cam2_llm sources, strip CR, then restart the HTTP server."""
    if len(py_sys.argv) != 1:
        raise SystemExit("usage: deploy_cam2_llm.py")
    repo = Path(__file__).resolve().parents[2]
    source = repo / "maixcam" / "cam2_llm"
    target = load_camera_ssh()
    flags = ssh_options(target)
    ssh_base = ["ssh", *flags, target.remote]
    _run(ssh_base + ["mkdir -p /root/welcomebot-cam2-llm"])
    for name in _FILES:
        local = source / name
        _run(["scp", *flags, str(local), target.remote + ":/root/welcomebot-cam2-llm/" + name])
    names = " ".join("/root/welcomebot-cam2-llm/" + name for name in _FILES)
    _run(ssh_base + ["sed -i 's/\\r$//' " + names + "; bash /root/welcomebot-cam2-llm/restart_server.sh"])


def _run(command: list[str]) -> None:
    completed = subprocess.run(command, check=False)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
