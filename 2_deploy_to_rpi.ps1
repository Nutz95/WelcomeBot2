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
  kills any residual uvicorn / native kiosk, starts the web app on :8080.

  On the Pi after deploy:
    welcomebot       kill residual + run web foreground (terminal)
    welcomebot-bg    kill residual + run web background
    welcomebot-kiosk native pygame window (no Chromium)
    welcomebot-kiosk portrait_cw | portrait_ccw | landscape
    welcomebot-stop  kill residual only
    Desktop icon     WelcomeBot → same as welcomebot-bg
    Desktop icon     WelcomeBot Portrait / Portrait inverse / Paysage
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
if .venv/bin/python -c 'import fastapi, uvicorn, jinja2, httpx, yaml, paho.mqtt.client, pygame' >/dev/null 2>&1; then
  echo 'python deps already importable — skip pip'
else
  echo 'deps missing — pip install (90s cap, continue if imports already work)'
  if ! timeout 90 pip install -q -r requirements.txt; then
    if .venv/bin/python -c 'import fastapi, uvicorn, httpx, paho.mqtt.client, pygame' >/dev/null 2>&1; then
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

$launcherLocal = Join-Path $Root "scripts\rpi\install_launchers.sh"
if (-not (Test-Path -LiteralPath $launcherLocal)) {
    throw "Missing scripts/rpi/install_launchers.sh"
}
$remoteScript = [System.IO.File]::ReadAllText($launcherLocal).Replace("`r", "")
$remoteScript = "APP_DIR='$remoteDir'`nWEB_PORT='$WebPort'`nbash -s -- '$remoteDir' '$WebPort' << 'INSTALL_EOF'`n" + $remoteScript + "`nINSTALL_EOF`n"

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
Write-Host "On the Pi (new terminal): welcomebot | welcomebot-bg | welcomebot-kiosk | welcomebot-stop" -ForegroundColor Green
