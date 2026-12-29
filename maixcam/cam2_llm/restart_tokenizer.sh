#!/bin/bash
# Restart the Maix tokenizer HTTP server, then the WelcomeBot LLM server.
set -euo pipefail
for pid in $(pidof python3 || true); do
  cmd=$(tr '\0' ' ' < "/proc/$pid/cmdline" || true)
  case "$cmd" in
    *tokenizer_server.py*|*main.py*)
      kill "$pid" || true
      ;;
  esac
done
sleep 2
nohup /usr/bin/python3 /opt/scripts/llm/tokenizer_server.py >/tmp/tokenizer_server.log 2>&1 &
sleep 2
python3 - <<'PY'
import json
import urllib.request
uid = json.loads(urllib.request.urlopen("http://127.0.0.1:12345/get_uid?tokenizer_type=qwen2.5", timeout=5).read().decode())
print("tokenizer_uid_ok", bool(uid.get("uid")))
PY
