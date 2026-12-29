#Requires -Version 5.1
<#
.SYNOPSIS
  Compile the configured HF model for MaixCAM2 at one max_context value.
#>
param(
    [Parameter(Mandatory = $true)]
    [int]$MaxContext,
    [string]$ConfigPath = "",
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $Here "Read-Pulsar2Config.ps1")
. (Join-Path $Here "..\..\scripts\common\Write-Step.ps1")

$cfg = Read-Pulsar2Config -ConfigPath $ConfigPath
$image = "pulsar2:{0}" -f $cfg.pulsar2_image_tag
$inputDir = Join-Path $cfg.WorkDir $cfg.model_dir_name
$outName = "{0}-{1}-CTX{2}" -f $cfg.model_dir_name, $cfg.chip_label, $MaxContext
$outputDir = Join-Path $cfg.WorkDir $outName

Write-Step -Message "Build $outName"
if ($WhatIf) {
    Write-Host "WHATIF: docker $image /opt/wb/run_build.sh $MaxContext /opt/wb/$($cfg.ConfigFileName)"
    exit 0
}

if (-not (Test-Path -LiteralPath (Join-Path $inputDir "config.json"))) {
    throw "Missing HF model at $inputDir. Run Download-HfModel.ps1 first."
}

$axBuild = Join-Path $cfg.WorkDir "ax-llm-build"
if (-not (Test-Path -LiteralPath (Join-Path $axBuild "tools\embed_process.sh"))) {
    Write-Step -Message "Clone AXERA-TECH/ax-llm-build"
    git -c core.autocrlf=false clone --depth 1 https://github.com/AXERA-TECH/ax-llm-build.git $axBuild
    if ($LASTEXITCODE -ne 0) {
        throw "git clone ax-llm-build failed"
    }
}

New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

Write-Step -Message "docker /opt/wb/run_build.sh $MaxContext /opt/wb/$($cfg.ConfigFileName)"
docker run --rm `
    --entrypoint /bin/bash `
    -v "$($cfg.WorkDir):/data" `
    -v "$($cfg.ToolDir):/opt/wb" `
    -w /data `
    $image `
    /opt/wb/run_build.sh $MaxContext "/opt/wb/$($cfg.ConfigFileName)"
if ($LASTEXITCODE -ne 0) {
    throw "pulsar2 llm_build2 failed for context $MaxContext"
}
Write-Host "Built $outputDir" -ForegroundColor Green
