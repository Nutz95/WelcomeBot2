#Requires -Version 5.1
<#
.SYNOPSIS
  Deploy maixcam/<App> to the MaixCam over SSH (zip+scp, no tar pipe).

.DESCRIPTION
  Builds a clean zip (no __pycache__/dist), uploads it, extracts under
  WELCOMEBOT_CAM_REMOTE_DIR. Optional -InstallApp runs app_store_cli install
  so the app appears in the Maix launcher (same end-state as MaixVision deploy).

  Env: WELCOMEBOT_CAM_WIFI_HOST (preferred) or WELCOMEBOT_CAM_HOST, …
#>
param(
    [ValidateSet("cam1_gesture")]
    [string]$App = "cam1_gesture",
    [switch]$InstallApp,
    [switch]$SkipRestart,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
$SourceDir = Join-Path $Root "maixcam\$App"

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-MaixCamMqttHost.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

if (-not (Test-Path -LiteralPath $SourceDir)) {
    throw "Missing source folder: maixcam\$App"
}
$mainPy = Join-Path $SourceDir "main.py"
if (-not (Test-Path -LiteralPath $mainPy)) {
    throw "maixcam\$App has no main.py (required for MaixVision / device entrypoint)."
}

$CamHost = $env:WELCOMEBOT_CAM_WIFI_HOST
if (-not $CamHost) {
    $CamHost = $env:WELCOMEBOT_CAM_HOST
}
if (-not $CamHost) {
    throw "Set WELCOMEBOT_CAM_WIFI_HOST or WELCOMEBOT_CAM_HOST (env or .env)."
}
$CamUser = $env:WELCOMEBOT_CAM_USER
if (-not $CamUser) {
    $CamUser = "root"
}
$RemoteDir = $env:WELCOMEBOT_CAM_REMOTE_DIR
if (-not $RemoteDir) {
    $RemoteDir = "/root/welcomebot-$($App.Replace('_', '-'))"
}
$SshPort = $env:WELCOMEBOT_CAM_SSH_PORT
if (-not $SshPort) {
    $SshPort = "22"
}

$remoteTarget = "${CamUser}@${CamHost}:${RemoteDir}"
$sshTarget = "${CamUser}@${CamHost}"
$sshArgs = @("-p", $SshPort, "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=8")
$scpArgs = @("-P", $SshPort, "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=8")

Write-Step -Message "Deploy maixcam/$App -> $remoteTarget"

$stage = Join-Path $env:TEMP ("welcomebot-maixcam-" + [guid]::NewGuid().ToString("N"))
$zipPath = Join-Path $env:TEMP ("welcomebot-" + $App + ".zip")
$remoteTmp = "/root/tmp"
$remoteZip = "$remoteTmp/welcomebot-$App.zip"
$remotePkgZip = "$remoteTmp/welcomebot-$App-maixpkg.zip"

if ($WhatIf) {
    Write-Host "WHATIF: zip $SourceDir -> scp $remoteZip -> extract $RemoteDir"
    if ($InstallApp) {
        Write-Host "WHATIF: app_store_cli install $remoteZip"
    }
    if (-not $SkipRestart) {
        Write-Host "WHATIF: restart python $RemoteDir/main.py"
    }
    exit 0
}

try {
    New-Item -ItemType Directory -Force -Path $stage | Out-Null
    Get-ChildItem -LiteralPath $SourceDir -Force | Where-Object {
        $_.Name -notin @("__pycache__", "dist", ".git") -and
        $_.Extension -ne ".pyc"
    } | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $stage $_.Name) -Recurse -Force
    }
    Get-ChildItem -LiteralPath $stage -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

    if (Test-Path -LiteralPath $zipPath) {
        Remove-Item -LiteralPath $zipPath -Force
    }
    Write-Step -Message "Build deploy zip"
    Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zipPath -Force

    & ssh @sshArgs $sshTarget "mkdir -p '$RemoteDir/logs' '$remoteTmp'"
    if ($LASTEXITCODE -ne 0) {
        throw "ssh mkdir failed with exit $LASTEXITCODE"
    }

    Write-Step -Message "Upload zip"
    & scp @scpArgs $zipPath "${CamUser}@${CamHost}:$remoteZip"
    if ($LASTEXITCODE -ne 0) {
        throw "scp zip failed with exit $LASTEXITCODE"
    }

    Write-Step -Message "Extract on device"
    $extract = @"
set -e
mkdir -p '$RemoteDir'
python3 - <<'PY'
import zipfile
zipfile.ZipFile('$remoteZip').extractall('$RemoteDir')
print('extracted')
PY
"@
    $extract = $extract.Replace("`r", "")
    $extractB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($extract))
    & ssh @sshArgs $sshTarget "echo $extractB64 | base64 -d | bash"
    if ($LASTEXITCODE -ne 0) {
        throw "remote extract failed with exit $LASTEXITCODE"
    }

    $mqttHost = Resolve-MaixCamMqttHost
    $mqttPort = $env:WELCOMEBOT_MQTT_PORT
    if (-not $mqttPort) {
        $mqttPort = "1883"
    }
    $mqttEnvLocal = Join-Path $env:TEMP "welcomebot-maixcam-mqtt.env"
    $mqttEnvBody = "WELCOMEBOT_MQTT_HOST=$mqttHost`nWELCOMEBOT_MQTT_PORT=$mqttPort`n"
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText($mqttEnvLocal, $mqttEnvBody, $utf8)
    Write-Step -Message "Write camera mqtt.env -> broker $mqttHost`:$mqttPort"
    & scp @scpArgs $mqttEnvLocal "${CamUser}@${CamHost}:$RemoteDir/mqtt.env"
    if ($LASTEXITCODE -ne 0) {
        throw "scp mqtt.env failed with exit $LASTEXITCODE"
    }

    if ($InstallApp) {
        $pkgZip = Get-ChildItem -LiteralPath (Join-Path $SourceDir "dist") -Filter "*.zip" -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
        if ($null -eq $pkgZip) {
            throw "No dist/*.zip — run .\Package-MaixCam.ps1 first (maixtool release)."
        }
        Write-Step -Message "Upload Maix package $($pkgZip.Name)"
        & scp @scpArgs $pkgZip.FullName "${CamUser}@${CamHost}:$remotePkgZip"
        if ($LASTEXITCODE -ne 0) {
            throw "scp package zip failed with exit $LASTEXITCODE"
        }
        Write-Step -Message "Install into Maix launcher (app_store_cli)"
        & ssh @sshArgs $sshTarget "app_store_cli install '$remotePkgZip' && echo app-installed"
        if ($LASTEXITCODE -ne 0) {
            throw "app_store_cli install failed with exit $LASTEXITCODE"
        }
        & scp @scpArgs $mqttEnvLocal "${CamUser}@${CamHost}:/maixapp/apps/welcomebot/mqtt.env"
        if ($LASTEXITCODE -ne 0) {
            throw "scp launcher mqtt.env failed with exit $LASTEXITCODE"
        }
    }

    if (-not $SkipRestart) {
        $restartDir = $RemoteDir
        if ($InstallApp) {
            $restartDir = "/maixapp/apps/welcomebot"
        }
        Write-Step -Message "Restart device entrypoint in $restartDir"
        $restart = @'
mkdir -p '__REMOTE__/logs'
timeout 3 killall python3 >/dev/null 2>&1 || true
sleep 1
timeout 3 killall -9 python3 >/dev/null 2>&1 || true
killall launcher launcher_daemon >/dev/null 2>&1 || true
sleep 1
cd '__REMOTE__'
export PYTHONUNBUFFERED=1
export WELCOMEBOT_CAM_STOP_LAUNCHER=1
setsid nohup python3 main.py >> logs/app.log 2>&1 </dev/null &
echo maixcam-started
exit 0
'@
        $restart = $restart.Replace('__REMOTE__', $restartDir).Replace("`r", "")
        $restartB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($restart))
        & ssh @sshArgs $sshTarget "echo $restartB64 | base64 -d | bash"
        if ($LASTEXITCODE -ne 0) {
            throw "ssh restart failed with exit $LASTEXITCODE"
        }
    }
    if (Test-Path -LiteralPath $mqttEnvLocal) {
        Remove-Item -LiteralPath $mqttEnvLocal -Force -ErrorAction SilentlyContinue
    }
}
finally {
    if (Test-Path -LiteralPath $stage) {
        Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Deploy OK: $remoteTarget" -ForegroundColor Green
Write-Host "SSH run: python3 $RemoteDir/main.py   # mqtt.env -> Pi Wi-Fi broker" -ForegroundColor Cyan
Write-Host "Packaged app: use launcher, tap EXIT (top-right) to leave." -ForegroundColor Cyan
