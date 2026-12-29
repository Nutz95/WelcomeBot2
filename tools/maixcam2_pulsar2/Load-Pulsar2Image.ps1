#Requires -Version 5.1
<#
.SYNOPSIS
  Download and docker-load the Pulsar2 image named in config.json.
#>
param(
    [string]$ConfigPath = "",
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $Here "Read-Pulsar2Config.ps1")
. (Join-Path $Here "..\..\scripts\common\Write-Step.ps1")

$cfg = Read-Pulsar2Config -ConfigPath $ConfigPath
$archiveName = Split-Path -Leaf $cfg.pulsar2_archive
$archivePath = Join-Path $cfg.WorkDir $archiveName
$url = "https://huggingface.co/{0}/resolve/main/{1}" -f $cfg.pulsar2_hf_repo, $cfg.pulsar2_archive
$image = "pulsar2:{0}" -f $cfg.pulsar2_image_tag

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker is not in PATH."
}

Write-Step -Message "Work dir $($cfg.WorkDir)"
if ($WhatIf) {
    Write-Host "WHATIF: download $url"
    Write-Host "WHATIF: docker load $archivePath"
    Write-Host "WHATIF: expect image $image"
    exit 0
}

New-Item -ItemType Directory -Force -Path $cfg.WorkDir | Out-Null

$loaded = docker images --format "{{.Repository}}:{{.Tag}}" | Where-Object { $_ -eq $image }
if ($loaded) {
    Write-Step -Message "Image $image already loaded"
}
else {
    if (-not (Test-Path -LiteralPath $archivePath)) {
        Write-Step -Message "Download $archiveName"
        & curl.exe -L --fail --retry 3 -o $archivePath $url
        if ($LASTEXITCODE -ne 0) {
            throw "Download failed: $url"
        }
    }
    Write-Step -Message "docker load $archiveName"
    docker load -i $archivePath
    if ($LASTEXITCODE -ne 0) {
        throw "docker load failed"
    }
}

Write-Step -Message "pulsar2 version"
docker run --rm `
    --entrypoint /bin/bash `
    -v "$($cfg.ToolDir):/opt/wb" `
    $image `
    /opt/wb/probe_image.sh
if ($LASTEXITCODE -ne 0) {
    throw "pulsar2 version failed for $image"
}
