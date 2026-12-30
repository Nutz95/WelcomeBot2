#Requires -Version 5.1
<#
.SYNOPSIS
  Load one MaixCAM2 mud over SSH and print kv_cache_num / CMM.
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$MudPath
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = (Resolve-Path (Join-Path $Here "..\..")).Path
. (Join-Path $Root "scripts\common\Import-DotEnv.ps1")
. (Join-Path $Root "scripts\common\Write-Step.ps1")
. (Join-Path $Root "scripts\common\Resolve-MaixCam2Ssh.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

$settings = Resolve-MaixCam2SshSettings
$sshArgs = @(
    "-p", $settings.Port,
    "-o", "StrictHostKeyChecking=accept-new",
    "-o", "BatchMode=yes",
    "-i", $settings.IdentityFile
)
$scpArgs = @(
    "-P", $settings.Port,
    "-o", "StrictHostKeyChecking=accept-new",
    "-i", $settings.IdentityFile
)

Write-Step -Message "Measure KV on $($settings.Remote) mud=$MudPath"
& ssh @sshArgs $settings.Remote "mkdir -p /root/tmp"
if ($LASTEXITCODE -ne 0) {
    throw "ssh mkdir /root/tmp failed"
}
& scp @scpArgs (Join-Path $Here "measure_kv.py") (Join-Path $Here "measure_kv.sh") "$($settings.Remote):/root/tmp/"
if ($LASTEXITCODE -ne 0) {
    throw "scp measure_kv scripts failed"
}
& ssh @sshArgs $settings.Remote "bash /root/tmp/measure_kv.sh $MudPath"
if ($LASTEXITCODE -ne 0) {
    throw "measure_kv.sh failed"
}
