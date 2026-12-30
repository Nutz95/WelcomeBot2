#Requires -Version 5.1
<#
.SYNOPSIS
  Package cam1_gesture and install it into the MaixCam launcher.

.DESCRIPTION
  Runs Package-MaixCam.ps1, then Deploy-MaixCam.ps1 -InstallApp.

  app_store_cli install replaces /maixapp/apps/welcomebot (the launcher app).
  Deploy writes mqtt.env so the camera publishes to the Pi Wi-Fi broker.
#>
param(
    [switch]$WhatIf,
    [switch]$SkipRestart
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

& (Join-Path $Root "Package-MaixCam.ps1") -WhatIf:$WhatIf
if (-not $?) {
    exit 1
}

& (Join-Path $Root "Deploy-MaixCam.ps1") -InstallApp -SkipRestart:$SkipRestart -WhatIf:$WhatIf
if (-not $?) {
    exit 1
}

Write-Host ""
Write-Host "Launcher app updated: /maixapp/apps/welcomebot" -ForegroundColor Green
if ($SkipRestart) {
    Write-Host "On the camera, quit the running app (EXIT) and open WelcomeBot again." -ForegroundColor Green
}
