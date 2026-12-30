#Requires -Version 5.1
<#
.SYNOPSIS
  Load .env and start the native pygame WelcomeBot window on this PC.
#>
param(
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

Write-Step -Message "Start native WelcomeBot kiosk"
& $python -m welcomebot.kiosk_main
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
