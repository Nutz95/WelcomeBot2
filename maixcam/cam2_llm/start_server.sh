#!/bin/bash
# Stop the Maix launcher, then serve the rebuilt 4k Qwen pack over HTTP.
set -euo pipefail
APP_DIR="${1:-/root/welcomebot-cam2-llm}"
MUD="${2:-/root/models/Qwen2.5-1.5B-Instruct-AX630C-CTX4096/model.mud}"
MODEL_ID="${3:-qwen2.5-1.5b-ctx4096}"
PORT="${4:-8001}"
bash "$APP_DIR/stop_launcher.sh"
echo 1 > /proc/ax_proc/npu/enable || true
sleep 1
cd "$APP_DIR"
export PYTHONUNBUFFERED=1
exec python3 main.py "$MUD" "$MODEL_ID" "$PORT"
