#!/bin/bash
# Install WelcomeBot Pi launchers and desktop icons.
set -euo pipefail
APP_DIR="${1:?app dir}"
WEB_PORT="${2:?web port}"
BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR" "$HOME/bin" "$HOME/.local/share/applications" "$APP_DIR/logs"

install_launcher() {
  local name="$1"
  local body="$2"
  printf '%s\n' "$body" > "$BIN_DIR/$name"
  chmod +x "$BIN_DIR/$name"
  ln -sfn "$BIN_DIR/$name" "$HOME/bin/$name"
}

STOP_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-${WEB_PORT}}"
pkill -f 'uvicorn welcomebot.app_factory:app' >/dev/null 2>&1 || true
pkill -f 'welcomebot.kiosk_main' >/dev/null 2>&1 || true
pkill -f 'welcomebot.host_metrics_main' >/dev/null 2>&1 || true
if command -v wlr-randr >/dev/null 2>&1; then
  hdmi="\$(wlr-randr | awk '/^HDMI/{print \$1; exit}')"
  if [ -n "\$hdmi" ]; then
    wlr-randr --output "\$hdmi" --transform normal >/dev/null 2>&1 || true
  fi
fi
for browser in chromium chromium-browser; do
  pkill -f "\${browser}.*127.0.0.1:\${WEB_PORT}" >/dev/null 2>&1 || true
done
for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
  if ! ss -ltn | grep -q ":\${WEB_PORT} "; then
    break
  fi
  sleep 0.2
done
echo "welcomebot stopped"
EOF
)

ENV_BODY=$(cat << EOF
#!/bin/bash
APP_DIR="\${WELCOMEBOT_HOME:-${APP_DIR}}"
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-${WEB_PORT}}"
"\$HOME/.local/bin/welcomebot-stop" >/dev/null
cd "\$APP_DIR" || exit 1
if [ -f .env ]; then
  set -a
  . <(tr -d '\r' < .env)
  set +a
fi
EOF
)

FG_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
. "\$HOME/.local/bin/welcomebot-env"
exec "\$APP_DIR/.venv/bin/python" -m uvicorn welcomebot.app_factory:app --host 0.0.0.0 --port "\$WEB_PORT" --no-access-log
EOF
)

BG_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
mkdir -p "\${WELCOMEBOT_HOME:-${APP_DIR}}/logs"
. "\$HOME/.local/bin/welcomebot-env"
setsid "\$APP_DIR/.venv/bin/python" -m uvicorn welcomebot.app_factory:app --host 0.0.0.0 --port "\$WEB_PORT" --no-access-log \\
  >"\$APP_DIR/logs/web.log" 2>&1 </dev/null &
echo "\$!"
EOF
)

DESKTOP_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-${WEB_PORT}}"
"\$HOME/.local/bin/welcomebot-bg" >/dev/null
URL="http://127.0.0.1:\${WEB_PORT}"
if command -v notify-send >/dev/null 2>&1; then
  notify-send "WelcomeBot" "Démarré — \${URL}" || true
fi
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "\${URL}" >/dev/null 2>&1 &
fi
EOF
)

KIOSK_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
"\$HOME/.local/bin/welcomebot-stop" >/dev/null
. "\$HOME/.local/bin/welcomebot-env"
if [ -n "\${1:-}" ]; then
  export WELCOMEBOT_DISPLAY_ORIENTATION="\$1"
elif [ -n "\${WELCOMEBOT_KIOSK_ORIENTATION:-}" ]; then
  export WELCOMEBOT_DISPLAY_ORIENTATION="\$WELCOMEBOT_KIOSK_ORIENTATION"
fi
cd "\${WELCOMEBOT_HOME:-${APP_DIR}}" || exit 1
export WELCOMEBOT_KIOSK_FULLSCREEN=1
export XDG_RUNTIME_DIR="\${XDG_RUNTIME_DIR:-/run/user/\$(id -u)}"
export WAYLAND_DISPLAY="\${WAYLAND_DISPLAY:-wayland-0}"
exec "\$APP_DIR/.venv/bin/python" -m welcomebot.kiosk_main
EOF
)

kiosk_desktop_body() {
  local orientation="$1"
  local label="$2"
  cat << EOF
#!/bin/bash
set -euo pipefail
if command -v notify-send >/dev/null 2>&1; then
  notify-send "WelcomeBot" "${label}" || true
fi
exec "\$HOME/.local/bin/welcomebot-kiosk" "${orientation}"
EOF
}

STOP_DESKTOP_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
"\$HOME/.local/bin/welcomebot-stop"
if command -v notify-send >/dev/null 2>&1; then
  notify-send "WelcomeBot" "Arrêté" || true
fi
EOF
)

write_desktop_entry() {
  local file="$1"
  local name="$2"
  local comment="$3"
  local exec_bin="$4"
  local icon="$5"
  cat > "$file" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=$name
Comment=$comment
Exec=$exec_bin
Path=${APP_DIR}
Icon=$icon
Terminal=false
Categories=Utility;
StartupNotify=true
EOF
  chmod +x "$file"
}

publish_desktop_entry() {
  local src="$1"
  local dest="$2"
  if [ -d "$HOME/Desktop" ]; then
    cp "$src" "$dest"
    chmod +x "$dest"
    if command -v gio >/dev/null 2>&1; then
      gio set "$dest" metadata::trusted true 2>/dev/null || true
    fi
  fi
}

install_launcher welcomebot-stop "$STOP_BODY"
install_launcher welcomebot-env "$ENV_BODY"
install_launcher welcomebot "$FG_BODY"
install_launcher welcomebot-bg "$BG_BODY"
install_launcher welcomebot-desktop "$DESKTOP_BODY"
install_launcher welcomebot-kiosk "$KIOSK_BODY"
install_launcher welcomebot-kiosk-portrait "$(kiosk_desktop_body portrait_cw "Kiosk portrait")"
install_launcher welcomebot-kiosk-portrait-ccw "$(kiosk_desktop_body portrait_ccw "Kiosk portrait inverse")"
install_launcher welcomebot-kiosk-landscape "$(kiosk_desktop_body landscape "Kiosk paysage")"
install_launcher welcomebot-stop-desktop "$STOP_DESKTOP_BODY"

APP_SHARE="$HOME/.local/share/applications"
write_desktop_entry "$APP_SHARE/welcomebot.desktop" "WelcomeBot" "Start WelcomeBot and open http://127.0.0.1:${WEB_PORT}" "$BIN_DIR/welcomebot-desktop" "applications-internet"
write_desktop_entry "$APP_SHARE/welcomebot-kiosk-portrait.desktop" "WelcomeBot Portrait" "Start the native kiosk in portrait clockwise" "$BIN_DIR/welcomebot-kiosk-portrait" "video-display"
write_desktop_entry "$APP_SHARE/welcomebot-kiosk-portrait-ccw.desktop" "WelcomeBot Portrait inverse" "Start the native kiosk in portrait counter-clockwise" "$BIN_DIR/welcomebot-kiosk-portrait-ccw" "video-display"
write_desktop_entry "$APP_SHARE/welcomebot-kiosk-landscape.desktop" "WelcomeBot Paysage" "Start the native kiosk in landscape" "$BIN_DIR/welcomebot-kiosk-landscape" "video-display"
write_desktop_entry "$APP_SHARE/welcomebot-stop.desktop" "WelcomeBot Stop" "Stop the WelcomeBot web app" "$BIN_DIR/welcomebot-stop-desktop" "process-stop"
publish_desktop_entry "$APP_SHARE/welcomebot.desktop" "$HOME/Desktop/WelcomeBot.desktop"
publish_desktop_entry "$APP_SHARE/welcomebot-kiosk-portrait.desktop" "$HOME/Desktop/WelcomeBot-Portrait.desktop"
publish_desktop_entry "$APP_SHARE/welcomebot-kiosk-portrait-ccw.desktop" "$HOME/Desktop/WelcomeBot-Portrait-inverse.desktop"
publish_desktop_entry "$APP_SHARE/welcomebot-kiosk-landscape.desktop" "$HOME/Desktop/WelcomeBot-Paysage.desktop"
publish_desktop_entry "$APP_SHARE/welcomebot-stop.desktop" "$HOME/Desktop/WelcomeBot-Stop.desktop"
rm -f "$HOME/Desktop/WelcomeBot-Kiosk.desktop" "$APP_SHARE/welcomebot-kiosk.desktop"
rm -f "$BIN_DIR/welcomebot-kiosk-desktop" "$HOME/bin/welcomebot-kiosk-desktop"

ensure_path_line() {
  local file="$1"
  touch "$file"
  if ! grep -q 'WelcomeBot launcher PATH' "$file" 2>/dev/null; then
    printf '\n# WelcomeBot launcher PATH\nexport PATH="$HOME/.local/bin:$HOME/bin:$PATH"\n' >> "$file"
  fi
}
ensure_path_line "$HOME/.bashrc"
ensure_path_line "$HOME/.profile"
