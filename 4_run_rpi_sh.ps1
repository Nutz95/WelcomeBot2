#Requires -Version 5.1
<#
.SYNOPSIS
  Upload a local .sh script to the Raspberry Pi and execute it.

.DESCRIPTION
  Reads WELCOMEBOT_RPI_* from .env, copies the script to /tmp with LF endings,
  then runs it over SSH.

  Examples:
    .\4_run_rpi_sh.ps1 .\scripts\rpi\check_pi_power.sh
    .\4_run_rpi_sh.ps1 -Script .\scripts\open_mosquitto_lan.sh
#>
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Script,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$ScriptArgs = @()
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-RpiSsh.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

if (-not (Test-Path -LiteralPath $Script)) {
    throw "Script not found: $Script"
}
$resolved = (Resolve-Path -LiteralPath $Script).Path
$leaf = Split-Path -Leaf $resolved
if (-not $leaf.EndsWith(".sh")) {
    throw "Expected a .sh script, got: $leaf"
}

$settings = Resolve-RpiSshSettings
$sshArgs = Get-RpiSshArgumentList -Settings $settings -BatchMode
$remotePath = "/tmp/$leaf"
$lfPath = Join-Path $env:TEMP ("welcomebot-rpi-" + $leaf)
$raw = [System.IO.File]::ReadAllText($resolved)
$utf8 = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText($lfPath, $raw.Replace("`r", ""), $utf8)

try {
    Write-Step -Message "Upload $leaf -> $($settings.Remote):$remotePath"
    $scpArgs = @(
        "-P", $settings.Port,
        "-o", "StrictHostKeyChecking=accept-new",
        "-i", $settings.IdentityFile,
        $lfPath,
        "$($settings.Remote):$remotePath"
    )
    & scp @scpArgs
    if ($LASTEXITCODE -ne 0) {
        throw "scp failed with exit $LASTEXITCODE"
    }

    $quotedArgs = @()
    foreach ($item in $ScriptArgs) {
        $quotedArgs += ("'" + ($item.Replace("'", "'\''")) + "'")
    }
    $remoteCmd = "chmod +x '$remotePath' && bash '$remotePath'"
    if ($quotedArgs.Count -gt 0) {
        $remoteCmd = "$remoteCmd " + ($quotedArgs -join " ")
    }
    Write-Step -Message "Remote exec: $remoteCmd"
    & ssh @sshArgs $settings.Remote $remoteCmd
    exit $LASTEXITCODE
}
finally {
    if (Test-Path -LiteralPath $lfPath) {
        Remove-Item -LiteralPath $lfPath -Force -ErrorAction SilentlyContinue
    }
}
