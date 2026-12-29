#Requires -Version 5.1
<#
.SYNOPSIS
  Download Pulsar2 + HF weights, then compile every max_contexts entry.
#>
param(
    [int[]]$MaxContext = @(),
    [string]$ConfigPath = "",
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $Here "Read-Pulsar2Config.ps1")
. (Join-Path $Here "..\..\scripts\common\Write-Step.ps1")

$cfg = Read-Pulsar2Config -ConfigPath $ConfigPath
$contexts = $MaxContext
if ($contexts.Count -eq 0) {
    $contexts = @($cfg.max_contexts)
}

Write-Step -Message "Rebuild $($cfg.model_dir_name) contexts: $($contexts -join ', ')"
& (Join-Path $Here "Load-Pulsar2Image.ps1") -ConfigPath $cfg.ConfigPath -WhatIf:$WhatIf
if ($LASTEXITCODE -ne 0) {
    throw "Load-Pulsar2Image.ps1 failed"
}
& (Join-Path $Here "Download-HfModel.ps1") -ConfigPath $cfg.ConfigPath -WhatIf:$WhatIf
if ($LASTEXITCODE -ne 0) {
    throw "Download-HfModel.ps1 failed"
}
foreach ($ctx in $contexts) {
    & (Join-Path $Here "Build-MaixCam2Llm.ps1") -MaxContext $ctx -ConfigPath $cfg.ConfigPath -WhatIf:$WhatIf
    if ($LASTEXITCODE -ne 0) {
        throw "Build-MaixCam2Llm.ps1 failed for context $ctx"
    }
}
