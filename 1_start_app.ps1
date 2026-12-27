#Requires -Version 5.1
<#
.SYNOPSIS
  Load .env, optionally an LLM overlay, use the repo venv, and start the FastAPI host app.
#>
param(
    [string]$HostAddress = "127.0.0.1",
    [int]$Port = 8000,
    [string]$LlmProfile = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
Set-Location $Root

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Select-LlmProfile.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-WelcomeBotVenv.ps1")
Import-DotEnv -Path (Join-Path $Root ".env")
$profile = Select-LlmProfile -Root $Root -Requested $LlmProfile
if ($profile -ne "") {
    Import-DotEnv -Path (Join-Path $Root (".env." + $profile)) -Overwrite
    Write-Step -Message "LLM profile $profile"
}
$python = Resolve-WelcomeBotVenv -RepoRoot $Root

Write-Step -Message "Start welcomebot on http://${HostAddress}:$Port"
& $python -m uvicorn welcomebot.app_factory:app --host $HostAddress --port $Port --reload --no-access-log
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
