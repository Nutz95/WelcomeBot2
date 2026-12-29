#Requires -Version 5.1
# Dot-source after Import-DotEnv. MaixCAM2 SSH only — never reads WELCOMEBOT_CAM_*.

function Get-MaixCam2UsbFallbackHosts {
    <#
    .SYNOPSIS
      USB NDIS camera addresses from WELCOMEBOT_MAIXCAM2_USB_HOSTS.
    #>
    $raw = $env:WELCOMEBOT_MAIXCAM2_USB_HOSTS
    if (-not $raw) {
        return @()
    }
    $hosts = New-Object System.Collections.Generic.List[string]
    foreach ($part in $raw.Split(",")) {
        $item = $part.Trim()
        if ($item -and -not $hosts.Contains($item)) {
            [void]$hosts.Add($item)
        }
    }
    return @($hosts)
}

function Get-MaixCam2UsbNeighborHosts {
    <#
    .SYNOPSIS
      Guess camera IPs on USB NCM / RNDIS adapters of this PC.
    #>
    $candidates = New-Object System.Collections.Generic.List[string]
    $adapters = @(Get-NetAdapter -ErrorAction SilentlyContinue | Where-Object {
        $_.Status -eq "Up" -and
        $_.InterfaceDescription -match "(?i)UsbNcm|Remote\s+NDIS|RNDIS"
    })
    foreach ($adapter in $adapters) {
        $hostIps = @(Get-NetIPAddress -InterfaceIndex $adapter.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue |
            Where-Object { $_.IPAddress -notlike "169.254.*" -and $_.IPAddress -notlike "*.255" } |
            Select-Object -ExpandProperty IPAddress)
        $neighbors = @(Get-NetNeighbor -InterfaceIndex $adapter.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue |
            Where-Object { $_.State -in @("Reachable", "Stale", "Delay", "Probe", "Permanent") } |
            Select-Object -ExpandProperty IPAddress)
        foreach ($ip in @($neighbors + $hostIps)) {
            if ($ip -and -not $candidates.Contains($ip)) {
                [void]$candidates.Add($ip)
            }
        }
        foreach ($hostIp in $hostIps) {
            $parts = $hostIp.Split(".")
            if ($parts.Count -ne 4) {
                continue
            }
            $prefix = "{0}.{1}.{2}" -f $parts[0], $parts[1], $parts[2]
            foreach ($last in 1..5) {
                $guess = "$prefix.$last"
                if ($guess -ne $hostIp -and -not $candidates.Contains($guess)) {
                    [void]$candidates.Add($guess)
                }
            }
        }
    }
    return @($candidates)
}

function Assert-MaixCam2HostNotCam1 {
    <#
    .SYNOPSIS
      Refuse a host that belongs to MaixCAM 1.
    #>
    param(
        [Parameter(Mandatory = $true)]
        [string]$TargetHost
    )
    $cam1 = @(
        $env:WELCOMEBOT_CAM_HOST,
        $env:WELCOMEBOT_CAM_WIFI_HOST
    ) | Where-Object { $_ -and $_.Trim() -ne "" }
    foreach ($known in $cam1) {
        if ($TargetHost -eq $known.Trim()) {
            throw "Host $TargetHost is MaixCAM 1 (WELCOMEBOT_CAM_*). Use WELCOMEBOT_MAIXCAM2_* for MaixCAM 2."
        }
    }
}

function Resolve-MaixCam2SshSettings {
    <#
    .SYNOPSIS
      Read MaixCAM 2 SSH settings and pick a reachable host.
    #>
    param(
        [string]$RequestedHost = ""
    )
    $userName = $env:WELCOMEBOT_MAIXCAM2_USER
    if (-not $userName) {
        $userName = "root"
    }
    $port = $env:WELCOMEBOT_MAIXCAM2_SSH_PORT
    if (-not $port) {
        $port = "22"
    }
    $keyPath = $env:WELCOMEBOT_SSH_KEY_PATH
    if (-not $keyPath) {
        $keyPath = Join-Path $env:USERPROFILE ".ssh\id_ed25519"
    }

    $ordered = New-Object System.Collections.Generic.List[string]
    foreach ($item in @(
            $RequestedHost,
            $env:WELCOMEBOT_MAIXCAM2_HOST,
            $env:WELCOMEBOT_MAIXCAM2_WIFI_HOST
        ) + @(Get-MaixCam2UsbFallbackHosts) + @(Get-MaixCam2UsbNeighborHosts)) {
        if (-not $item) {
            continue
        }
        $trim = $item.Trim()
        if ($trim -and -not $ordered.Contains($trim)) {
            [void]$ordered.Add($trim)
        }
    }
    if ($ordered.Count -eq 0) {
        throw "Set WELCOMEBOT_MAIXCAM2_WIFI_HOST or WELCOMEBOT_MAIXCAM2_HOST in .env."
    }

    $chosen = ""
    foreach ($candidate in $ordered) {
        Assert-MaixCam2HostNotCam1 -TargetHost $candidate
        if (Test-MaixCam2TcpPort -TargetHost $candidate -Port ([int]$port)) {
            $chosen = $candidate
            break
        }
    }
    if (-not $chosen) {
        throw "No MaixCAM 2 SSH port open among: $($ordered -join ', ')"
    }

    return [pscustomobject]@{
        Host         = $chosen
        User         = $userName
        Port         = $port
        IdentityFile = $keyPath
        Remote       = "${userName}@${chosen}"
        Candidates   = @($ordered)
    }
}

function Test-MaixCam2TcpPort {
    <#
    .SYNOPSIS
      True when TCP port is open on the camera.
    #>
    param(
        [Parameter(Mandatory = $true)][string]$TargetHost,
        [Parameter(Mandatory = $true)][int]$Port,
        [int]$TimeoutMs = 1500
    )
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $async = $client.BeginConnect($TargetHost, $Port, $null, $null)
        if (-not $async.AsyncWaitHandle.WaitOne($TimeoutMs, $false)) {
            return $false
        }
        $client.EndConnect($async)
        return $true
    }
    catch {
        return $false
    }
    finally {
        $client.Close()
    }
}
