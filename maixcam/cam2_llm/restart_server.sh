#!/bin/bash
# Restart the camera LLM HTTP server without touching the tokenizer.
set -euo pipefail
for pid in $(pidof python3 || true); do
  if tr '\0' ' ' < "/proc/$pid/cmdline" | grep -q 'main.py'; then
    kill "$pid" || true
  fi
done
sleep 2
nohup bash /root/welcomebot-cam2-llm/start_server.sh >/tmp/cam2_llm.log 2>&1 &
echo restarted
