#!/bin/bash
# Keep the Maix launcher down until reboot. systemd Restart=no; do not disable.
set -euo pipefail
systemctl stop launcher.service >/dev/null 2>&1 || true
_kill_named() {
  local name="$1"
  local pids
  pids="$(pidof "$name" || true)"
  if [ -n "$pids" ]; then
    kill $pids || true
  fi
}
_kill_named launcher
_kill_named launcher_daemon
for _ in 1 2 3 4 5; do
  if ! pidof launcher >/dev/null 2>&1 && ! pidof launcher_daemon >/dev/null 2>&1; then
    echo "launcher held down until reboot"
    exit 0
  fi
  _kill_named launcher
  _kill_named launcher_daemon
  sleep 0.4
done
echo "launcher still running: launcher=$(pidof launcher || true) daemon=$(pidof launcher_daemon || true)" >&2
exit 1
