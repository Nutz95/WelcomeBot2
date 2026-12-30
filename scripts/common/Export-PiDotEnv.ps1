#Requires -Version 5.1
# Dot-source after Import-DotEnv and Select-LlmProfile.

function Get-LanIPv4ForHost {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RemoteHost
    )
    $remote = $null
    if (-not [System.Net.IPAddress]::TryParse($RemoteHost, [ref]$remote)) {
        return ""
    }
    try {
        $routed = @(Find-NetRoute -RemoteIPAddress $RemoteHost -ErrorAction Stop)
        foreach ($item in $routed) {
            if ($item.IPAddress -and $item.IPAddress -notlike "127.*") {
                return $item.IPAddress
            }
        }
    }
    catch {
        # Fall through to a same-subnet Preferred address when the route lookup fails.
    }
    $remoteBytes = $remote.GetAddressBytes()
    $candidates = @(Get-NetIPAddress -AddressFamily IPv4 | Where-Object {
        $_.IPAddress -notlike "127.*" -and
        $_.PrefixOrigin -ne "WellKnown" -and
        $_.IPAddress -notlike "169.254.*" -and
        $_.AddressState -eq "Preferred"
    })
    foreach ($item in $candidates) {
        $local = [System.Net.IPAddress]::Parse($item.IPAddress).GetAddressBytes()
        if ($local[0] -eq $remoteBytes[0] -and $local[1] -eq $remoteBytes[1] -and $local[2] -eq $remoteBytes[2]) {
            return $item.IPAddress
        }
    }
    return ""
}

function ConvertTo-PiLlmBaseUrl {
    param(
        [Parameter(Mandatory = $true)]
        [string]$BaseUrl,
        [Parameter(Mandatory = $true)]
        [string]$PiHost
    )
    $uri = [Uri]$BaseUrl
    if ($uri.Host -ne "127.0.0.1" -and $uri.Host -ne "localhost") {
        return $BaseUrl
    }
    $lan = Get-LanIPv4ForHost -RemoteHost $PiHost
    if ($lan -eq "") {
        throw "WELCOMEBOT_LLM_BASE_URL is loopback. Set a LAN URL the Pi can reach, for example http://<pc-lan-ip>:8080/v1."
    }
    $builder = New-Object System.UriBuilder $uri
    $builder.Host = $lan
    return $builder.Uri.AbsoluteUri.TrimEnd("/")
}

function Export-PiDotEnv {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Root,
        [Parameter(Mandatory = $true)]
        [string]$Destination,
        [string]$LlmProfile = "",
        [Parameter(Mandatory = $true)]
        [string]$PiHost,
        [string]$RemoteAppDir = ""
    )
    $base = Join-Path $Root ".env"
    if (-not (Test-Path -LiteralPath $base)) {
        throw "Missing .env"
    }
    $lines = [System.Collections.Generic.List[string]]::new()
    foreach ($line in @(Get-Content -LiteralPath $base)) {
        [void]$lines.Add($line)
    }
    $profile = Select-LlmProfile -Root $Root -Requested $LlmProfile
    if ($profile -ne "") {
        $overlay = Join-Path $Root (".env." + $profile)
        foreach ($line in @(Get-Content -LiteralPath $overlay)) {
            [void]$lines.Add($line)
        }
    }
    $map = [ordered]@{}
    $order = New-Object System.Collections.Generic.List[string]
    foreach ($line in $lines) {
        $trim = $line.Trim()
        if ($trim -eq "" -or $trim.StartsWith("#")) {
            continue
        }
        $parts = $trim.Split("=", 2)
        if ($parts.Count -ne 2) {
            continue
        }
        $name = $parts[0].Trim()
        $value = $parts[1].Trim().Trim('"').Trim("'")
        if (-not $map.Contains($name)) {
            [void]$order.Add($name)
        }
        $map[$name] = $value
    }
    if ($map.Contains("WELCOMEBOT_LLM_PI_BASE_URL") -and $map["WELCOMEBOT_LLM_PI_BASE_URL"] -ne "") {
        $map["WELCOMEBOT_LLM_BASE_URL"] = $map["WELCOMEBOT_LLM_PI_BASE_URL"]
    }
    elseif ($map.Contains("WELCOMEBOT_LLM_BASE_URL")) {
        $map["WELCOMEBOT_LLM_BASE_URL"] = ConvertTo-PiLlmBaseUrl -BaseUrl $map["WELCOMEBOT_LLM_BASE_URL"] -PiHost $PiHost
    }
    [void]$map.Remove("WELCOMEBOT_LLM_PI_BASE_URL")
    $caSource = ""
    if ($map.Contains("WELCOMEBOT_LLM_CA_FILE") -and $map["WELCOMEBOT_LLM_CA_FILE"] -ne "") {
        $caSource = $map["WELCOMEBOT_LLM_CA_FILE"]
        if (-not (Test-Path -LiteralPath $caSource)) {
            throw "WELCOMEBOT_LLM_CA_FILE is missing: $caSource"
        }
        if ($RemoteAppDir -ne "") {
            $map["WELCOMEBOT_LLM_CA_FILE"] = ($RemoteAppDir.TrimEnd("/") + "/tls/basalt-ca.crt")
        }
    }
    $map["WELCOMEBOT_MQTT_HOST"] = "127.0.0.1"
    $map["WELCOMEBOT_UI_PROFILE"] = "kiosk"
    $camWifi = ""
    if ($map.Contains("WELCOMEBOT_CAM_WIFI_HOST")) {
        $camWifi = $map["WELCOMEBOT_CAM_WIFI_HOST"]
    }
    if ($camWifi -ne "") {
        $map["WELCOMEBOT_CAM_HOST"] = $camWifi
        $map["WELCOMEBOT_CAM_BASE_URL"] = "http://${camWifi}:8000"
    }
    $out = New-Object System.Collections.Generic.List[string]
    foreach ($name in $order) {
        if (-not $map.Contains($name)) {
            continue
        }
        [void]$out.Add("$name=$($map[$name])")
    }
    foreach ($name in @("WELCOMEBOT_MQTT_HOST", "WELCOMEBOT_UI_PROFILE", "WELCOMEBOT_CAM_HOST", "WELCOMEBOT_CAM_BASE_URL")) {
        if ($order -notcontains $name) {
            [void]$out.Add("$name=$($map[$name])")
        }
    }
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllLines($Destination, $out, $utf8)
    return [pscustomobject]@{
        Profile  = $profile
        CaSource = $caSource
    }
}
