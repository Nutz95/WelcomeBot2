#Requires -Version 5.1
<#
.SYNOPSIS
  Download the Hugging Face source model named in config.json.
#>
param(
    [string]$ConfigPath = "",
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $Here "Read-Pulsar2Config.ps1")
. (Join-Path $Here "..\..\scripts\common\Write-Step.ps1")
. (Join-Path $Here "..\..\scripts\common\Resolve-WelcomeBotVenv.ps1")

$cfg = Read-Pulsar2Config -ConfigPath $ConfigPath
$dest = Join-Path $cfg.WorkDir $cfg.model_dir_name
$marker = Join-Path $dest "config.json"

Write-Step -Message "HF model $($cfg.hf_model) -> $dest"
if ($WhatIf) {
    Write-Host "WHATIF: hf download $($cfg.hf_model)"
    exit 0
}

if (Test-Path -LiteralPath $marker) {
    Write-Step -Message "Model already present"
    exit 0
}

New-Item -ItemType Directory -Force -Path $cfg.WorkDir | Out-Null
$python = Resolve-WelcomeBotVenv -RepoRoot $cfg.RepoRoot
& $python -m pip install --disable-pip-version-check -q "huggingface_hub"
if ($LASTEXITCODE -ne 0) {
    throw "pip install huggingface_hub failed"
}
$helper = Join-Path $Here "download_hf_snapshot.py"
& $python $helper $cfg.hf_model $dest
if ($LASTEXITCODE -ne 0) {
    throw "Hugging Face download failed for $($cfg.hf_model)"
}
if (-not (Test-Path -LiteralPath $marker)) {
    throw "Download finished but config.json is missing in $dest"
}
