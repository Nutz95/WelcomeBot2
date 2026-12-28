#Requires -Version 5.1
<#
.SYNOPSIS
  Deploy WelcomeBot to the Raspberry Pi, kill any residual uvicorn, and start it.

.DESCRIPTION
  One-shot from the PC:
    .\2_deploy_to_rpi.ps1
    .\2_deploy_to_rpi.ps1 -LlmProfile basalt

  Uploads welcomebot/ config/ requirements.txt (no __pycache__), installs venv deps,
  installs launchers under ~/.local/bin (always usable after a new terminal),
  kills any residual uvicorn, starts the app on :8080.

  On the Pi after deploy:
    welcomebot       kill residual + run foreground (terminal)
    welcomebot-bg    kill residual + run background
    welcomebot-stop  kill residual only
    Desktop icon     WelcomeBot → same as welcomebot-bg
    Desktop icon     WelcomeBot Stop → welcomebot-stop

  Open from this PC: http://<WELCOMEBOT_RPI_HOST>:8080
  (not :8000 — that port is local 1_start_app.ps1 only)
#>
param(
    [string]$LlmProfile = "",
    [switch]$SkipRestart,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
$WebPort = 8080

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Select-LlmProfile.ps1")
. (Join-Path $Lib "Export-PiDotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-RpiSsh.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

$settings = Resolve-RpiSshSettings
$remoteDir = $env:WELCOMEBOT_RPI_APP_DIR
if (-not $remoteDir) {
    throw "Set WELCOMEBOT_RPI_APP_DIR in .env (private app path on the Pi)."
}
$sshArgs = Get-RpiSshArgumentList -Settings $settings -BatchMode
$scpBase = @(
    "-P", $settings.Port,
    "-o", "StrictHostKeyChecking=accept-new",
    "-i", $settings.IdentityFile
)

Write-Step -Message "Deploy host app -> $($settings.Remote):$remoteDir"

if ($WhatIf) {
    Write-Host "WHATIF: mkdir $remoteDir"
    Write-Host "WHATIF: tar upload welcomebot config requirements.txt (no __pycache__)"
    Write-Host "WHATIF: merge .env overlay and rewrite loopback LLM URL for the Pi"
    Write-Host "WHATIF: remote venv + ~/.local/bin/welcomebot* + kill + uvicorn :$WebPort"
    exit 0
}

$mkdirCmd = 'mkdir -p ''' + $remoteDir + '/logs'' "$HOME/.local/bin" "$HOME/bin" "$HOME/.local/share/applications"'
& ssh @sshArgs $settings.Remote $mkdirCmd
if ($LASTEXITCODE -ne 0) {
    throw "ssh mkdir failed with exit $LASTEXITCODE"
}

foreach ($item in @("welcomebot", "config", "requirements.txt")) {
    $local = Join-Path $Root $item
    if (-not (Test-Path -LiteralPath $local)) {
        throw "Missing deploy item: $item"
    }
}

Write-Step -Message "Upload tree (tar file + scp, UTF-8 safe)"
# PowerShell pipes decode bytes as text and replace accents with '?'.
$tarPath = Join-Path $env:TEMP "welcomebot-rpi-deploy.tar"
if (Test-Path -LiteralPath $tarPath) {
    Remove-Item -LiteralPath $tarPath -Force
}
$tarArgs = @(
    "-cf", $tarPath,
    "--exclude=__pycache__",
    "--exclude=*.pyc",
    "-C", $Root,
    "welcomebot",
    "config",
    "requirements.txt"
)
& tar @tarArgs
if ($LASTEXITCODE -ne 0) {
    throw "tar create failed with exit $LASTEXITCODE"
}
& scp @scpBase $tarPath "$($settings.Remote):/tmp/welcomebot-rpi-deploy.tar"
if ($LASTEXITCODE -ne 0) {
    throw "scp tar failed with exit $LASTEXITCODE"
}
& ssh @sshArgs $settings.Remote "rm -rf '$remoteDir/welcomebot' '$remoteDir/config' && cd '$remoteDir' && tar -xf /tmp/welcomebot-rpi-deploy.tar && rm -f /tmp/welcomebot-rpi-deploy.tar"
if ($LASTEXITCODE -ne 0) {
    throw "remote tar extract failed with exit $LASTEXITCODE"
}
Remove-Item -LiteralPath $tarPath -Force -ErrorAction SilentlyContinue

$envFile = Join-Path $Root ".env"
if (Test-Path -LiteralPath $envFile) {
    $mergedEnv = Join-Path $env:TEMP "welcomebot-rpi.env"
    $exported = Export-PiDotEnv -Root $Root -Destination $mergedEnv -LlmProfile $LlmProfile -PiHost $settings.Host -RemoteAppDir $remoteDir
    if ($exported.Profile -ne "") {
        Write-Step -Message "Upload .env with LLM profile $($exported.Profile)"
    }
    else {
        Write-Step -Message "Upload .env (LF endings)"
    }
    if ($exported.CaSource -ne "") {
        & ssh @sshArgs $settings.Remote "mkdir -p '$remoteDir/tls'"
        if ($LASTEXITCODE -ne 0) {
            throw "remote tls dir failed with exit $LASTEXITCODE"
        }
        & scp @scpBase $exported.CaSource "$($settings.Remote):$remoteDir/tls/basalt-ca.crt"
        if ($LASTEXITCODE -ne 0) {
            throw "scp CA certificate failed with exit $LASTEXITCODE"
        }
    }
    & scp @scpBase $mergedEnv "$($settings.Remote):$remoteDir/.env"
    Remove-Item -LiteralPath $mergedEnv -Force -ErrorAction SilentlyContinue
    if ($LASTEXITCODE -ne 0) {
        throw "scp .env failed with exit $LASTEXITCODE"
    }
}

$bootstrap = @"
set -e
cd '$remoteDir'
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
. .venv/bin/activate
if .venv/bin/python -c 'import fastapi, uvicorn, jinja2, httpx, yaml, paho.mqtt.client' >/dev/null 2>&1; then
  echo 'python deps already importable — skip pip'
else
  echo 'deps missing — pip install (45s cap, continue if imports already work)'
  if ! timeout 45 pip install -q -r requirements.txt; then
    if .venv/bin/python -c 'import fastapi, uvicorn, httpx, paho.mqtt.client' >/dev/null 2>&1; then
      echo 'pip failed but runtime imports ok — continue'
    else
      echo 'pip failed and required imports are missing' >&2
      exit 1
    fi
  fi
fi
"@
$bootstrap = $bootstrap.Replace("`r", "")

Write-Step -Message "Remote venv + pip install"
& ssh @sshArgs $settings.Remote $bootstrap
if ($LASTEXITCODE -ne 0) {
    throw "remote bootstrap failed with exit $LASTEXITCODE"
}

# Remote bash: install launchers into ~/.local/bin (Pi profile already prefers that path)
# and mirror into ~/bin; patch .bashrc so GUI terminals see the commands.
$remoteScript = @'
set -e
APP_DIR='__APP_DIR__'
WEB_PORT='__WEB_PORT__'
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
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-__WEB_PORT__}"
pkill -f 'uvicorn welcomebot.app_factory:app' >/dev/null 2>&1 || true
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
APP_DIR="\${WELCOMEBOT_HOME:-__APP_DIR__}"
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-__WEB_PORT__}"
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
mkdir -p "\${WELCOMEBOT_HOME:-__APP_DIR__}/logs"
. "\$HOME/.local/bin/welcomebot-env"
setsid "\$APP_DIR/.venv/bin/python" -m uvicorn welcomebot.app_factory:app --host 0.0.0.0 --port "\$WEB_PORT" --no-access-log \
  >"\$APP_DIR/logs/web.log" 2>&1 </dev/null &
echo "\$!"
EOF
)

DESKTOP_BODY=$(cat << EOF
#!/bin/bash
set -euo pipefail
WEB_PORT="\${WELCOMEBOT_WEB_PORT:-__WEB_PORT__}"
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
Path=__APP_DIR__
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
    # Raspberry Pi OS: right-click → Allow Launching, or mark trusted:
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
install_launcher welcomebot-stop-desktop "$STOP_DESKTOP_BODY"

DESKTOP_FILE="$HOME/.local/share/applications/welcomebot.desktop"
STOP_DESKTOP_FILE="$HOME/.local/share/applications/welcomebot-stop.desktop"
write_desktop_entry "$DESKTOP_FILE" "WelcomeBot" "Start WelcomeBot and open http://127.0.0.1:__WEB_PORT__" "$BIN_DIR/welcomebot-desktop" "applications-internet"
write_desktop_entry "$STOP_DESKTOP_FILE" "WelcomeBot Stop" "Stop the WelcomeBot web app" "$BIN_DIR/welcomebot-stop-desktop" "process-stop"
publish_desktop_entry "$DESKTOP_FILE" "$HOME/Desktop/WelcomeBot.desktop"
publish_desktop_entry "$STOP_DESKTOP_FILE" "$HOME/Desktop/WelcomeBot-Stop.desktop"

# GUI terminals are often non-login shells → need .bashrc, not only .profile.
ensure_path_line() {
  local file="$1"
  touch "$file"
  if ! grep -q 'WelcomeBot launcher PATH' "$file" 2>/dev/null; then
    printf '\n# WelcomeBot launcher PATH\nexport PATH="$HOME/.local/bin:$HOME/bin:$PATH"\n' >> "$file"
  fi
}
ensure_path_line "$HOME/.bashrc"
ensure_path_line "$HOME/.profile"
'@
$remoteScript = $remoteScript.Replace('__APP_DIR__', $remoteDir).Replace('__WEB_PORT__', "$WebPort")

if (-not $SkipRestart) {
    $remoteScript += @'

"$HOME/.local/bin/welcomebot-bg" >/dev/null
sleep 1
if ! pgrep -f 'uvicorn welcomebot.app_factory:app' >/dev/null; then
  echo 'uvicorn failed to start; last log lines:' >&2
  tail -n 40 "$APP_DIR/logs/web.log" >&2 || true
  exit 1
fi
echo welcomebot-web-started
exit 0
'@
    Write-Step -Message "Install launchers + kill residual + start on :$WebPort"
}
else {
    Write-Step -Message "Install ~/.local/bin/welcomebot* launchers (skip restart)"
}

$remoteScript = $remoteScript.Replace("`r", "")
$remoteB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($remoteScript))
& ssh @sshArgs $settings.Remote "echo $remoteB64 | base64 -d | bash"
if ($LASTEXITCODE -ne 0) {
    throw "remote launcher/restart failed with exit $LASTEXITCODE"
}

$url = "http://$($settings.Host):$WebPort"
Write-Host ""
Write-Host "Deploy OK — open: $url" -ForegroundColor Green
Write-Host "  (port $WebPort, not 8000)" -ForegroundColor Yellow
Write-Host "On the Pi (new terminal): welcomebot | welcomebot-bg | welcomebot-stop" -ForegroundColor Green
