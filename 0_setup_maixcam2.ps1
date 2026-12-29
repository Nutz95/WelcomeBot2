#Requires -Version 5.1
<#
.SYNOPSIS
  Install this PC's SSH public key on the MaixCAM 2.

.DESCRIPTION
  Uses WELCOMEBOT_MAIXCAM2_* only. Never talks to MaixCAM 1 (WELCOMEBOT_CAM_*).
  First run prompts once for the camera root password, then key auth is enough.
  After a reflash, stale known_hosts lines for that IP are removed.

  Examples:
    .\0_setup_maixcam2.ps1
    .\0_setup_maixcam2.ps1 -HostAddress your-maixcam2-wifi-host
#>
param(
    [string]$HostAddress = "",
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-MaixCam2Ssh.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) {
    throw "OpenSSH client (ssh) not found in PATH."
}
if (-not (Get-Command ssh-keygen -ErrorAction SilentlyContinue)) {
    throw "OpenSSH client (ssh-keygen) not found in PATH."
}

function Ensure-LocalEd25519Key {
    param([Parameter(Mandatory = $true)][string]$Path)
    $dir = Split-Path -Parent $Path
    if (-not (Test-Path -LiteralPath $dir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }
    $pub = "$Path.pub"
    if ((Test-Path -LiteralPath $Path) -and (Test-Path -LiteralPath $pub)) {
        return
    }
    Write-Step -Message "Generate local ed25519 key (no passphrase)"
    & ssh-keygen @("-t", "ed25519", "-f", $Path, "-N", "")
    if ($LASTEXITCODE -ne 0) {
        throw "ssh-keygen failed with exit $LASTEXITCODE"
    }
}

function Get-PublicKeyLine {
    param([Parameter(Mandatory = $true)][string]$Path)
    $raw = Get-Content -LiteralPath $Path -Raw
    $line = (($raw -replace "`r`n", "`n") -split "`n" |
        Where-Object { $_ -and $_.Trim() -ne "" } |
        Select-Object -First 1)
    if (-not $line) {
        throw "Empty public key at $Path"
    }
    return $line.Trim()
}

function Clear-MaixCam2KnownHost {
    param([Parameter(Mandatory = $true)][string]$TargetHost)
    Write-Step -Message "Remove stale known_hosts entry for $TargetHost"
    & ssh-keygen @("-R", $TargetHost) | Out-Null
}

function Install-MaixCam2AuthorizedKey {
    param(
        [Parameter(Mandatory = $true)]$Settings,
        [Parameter(Mandatory = $true)][string]$PubkeyLine
    )
    $sshArgs = @(
        "-p", $Settings.Port,
        "-o", "StrictHostKeyChecking=accept-new",
        "-i", $Settings.IdentityFile
    )
    $remoteCmd = "mkdir -p ~/.ssh && chmod 700 ~/.ssh && touch ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys && (grep -qxF -- '$PubkeyLine' ~/.ssh/authorized_keys >/dev/null 2>&1 || printf '%s\n' '$PubkeyLine' >> ~/.ssh/authorized_keys) && chmod 600 ~/.ssh/authorized_keys"
    Write-Step -Message "Install public key on $($Settings.Remote) (password prompt possible once)"
    & ssh @sshArgs $Settings.Remote $remoteCmd
    if ($LASTEXITCODE -ne 0) {
        throw "SSH key install failed with exit $LASTEXITCODE"
    }
}

function Get-MaixCam2SshBatchArgs {
    param([Parameter(Mandatory = $true)]$Settings)
    return @(
        "-p", $Settings.Port,
        "-o", "StrictHostKeyChecking=accept-new",
        "-o", "BatchMode=yes",
        "-i", $Settings.IdentityFile
    )
}

function Assert-MaixCam2KeyAuth {
    param([Parameter(Mandatory = $true)]$Settings)
    $sshArgs = Get-MaixCam2SshBatchArgs -Settings $Settings
    Write-Step -Message "Verify SSH key auth on $($Settings.Remote)"
    $probe = & ssh @sshArgs $Settings.Remote "echo KEY_OK"
    if ($LASTEXITCODE -ne 0) {
        throw "SSH key auth failed for $($Settings.Remote)."
    }
    $text = (($probe | Out-String) -replace "`r", "").Trim()
    if ($text -notmatch "KEY_OK") {
        throw "SSH key auth on $($Settings.Remote) did not return KEY_OK."
    }
}

function Read-MaixCam2DeviceId {
    param([Parameter(Mandatory = $true)][string]$ProbeText)
    foreach ($line in ($ProbeText -split "`n")) {
        $trim = $line.Trim().ToLowerInvariant()
        if ($trim -eq "") {
            continue
        }
        if ($trim.StartsWith("--")) {
            continue
        }
        return $trim
    }
    return ""
}

function Assert-MaixCam2Device {
    param([Parameter(Mandatory = $true)]$Settings)
    $sshArgs = Get-MaixCam2SshBatchArgs -Settings $Settings
    Write-Step -Message "Verify MaixCAM 2 identity"
    # Single quotes survive PowerShell and bash; Maix logs go to stdout after the id.
    $probe = & ssh @sshArgs $Settings.Remote "python3 -c 'from maix import sys; print(sys.device_id())'"
    if ($LASTEXITCODE -ne 0) {
        throw "Device identity probe failed for $($Settings.Remote)."
    }
    $deviceId = Read-MaixCam2DeviceId -ProbeText (($probe | Out-String) -replace "`r", "")
    if ($deviceId -notmatch "maixcam2") {
        throw "Host $($Settings.Host) reports device_id='$deviceId'. Expected a MaixCAM 2."
    }
    Write-Host "device_id=$deviceId" -ForegroundColor Green
}

$settings = Resolve-MaixCam2SshSettings -RequestedHost $HostAddress
Write-Step -Message "Target MaixCAM 2 $($settings.Remote):$($settings.Port)"
Write-Host "Candidates: $($settings.Candidates -join ', ')"

if ($WhatIf) {
    Write-Host "WHATIF: ensure key $($settings.IdentityFile)"
    Write-Host "WHATIF: install pubkey on $($settings.Remote)"
    Write-Host "WHATIF: require device_id maixcam2"
    exit 0
}

Ensure-LocalEd25519Key -Path $settings.IdentityFile
$pubkeyLine = Get-PublicKeyLine -Path "$($settings.IdentityFile).pub"
Clear-MaixCam2KnownHost -TargetHost $settings.Host
Install-MaixCam2AuthorizedKey -Settings $settings -PubkeyLine $pubkeyLine
Assert-MaixCam2KeyAuth -Settings $settings
Assert-MaixCam2Device -Settings $settings

Write-Host "MaixCAM 2 SSH setup OK" -ForegroundColor Green
Write-Host "SSH test: ssh -i `"$($settings.IdentityFile)`" -p $($settings.Port) $($settings.Remote)"
