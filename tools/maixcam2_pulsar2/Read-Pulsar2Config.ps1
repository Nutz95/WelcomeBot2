#Requires -Version 5.1
# Dot-source, then call Read-Pulsar2Config.

$script:Pulsar2ToolDir = $PSScriptRoot

function Read-Pulsar2Config {
    <#
    .SYNOPSIS
      Load tools/maixcam2_pulsar2/config.json and resolve the work directory.
    #>
    param(
        [string]$ConfigPath = ""
    )
    $here = $script:Pulsar2ToolDir
    if (-not $here) {
        $here = Split-Path -Parent $PSCommandPath
    }
    if (-not $ConfigPath) {
        $ConfigPath = Join-Path $here "config.json"
    }
    elseif (-not [System.IO.Path]::IsPathRooted($ConfigPath)) {
        $ConfigPath = Join-Path $here $ConfigPath
    }
    if (-not (Test-Path -LiteralPath $ConfigPath)) {
        throw "Missing Pulsar2 config: $ConfigPath"
    }
    $ConfigPath = (Resolve-Path -LiteralPath $ConfigPath).Path
    $cfg = Get-Content -LiteralPath $ConfigPath -Raw | ConvertFrom-Json
    $repoRoot = (Resolve-Path (Join-Path $here "..\..")).Path
    $work = $cfg.work_dir
    if (-not [System.IO.Path]::IsPathRooted($work)) {
        $work = Join-Path $repoRoot $work
    }
    $cfg | Add-Member -NotePropertyName RepoRoot -NotePropertyValue $repoRoot -Force
    $cfg | Add-Member -NotePropertyName WorkDir -NotePropertyValue $work -Force
    $cfg | Add-Member -NotePropertyName ToolDir -NotePropertyValue $here -Force
    $cfg | Add-Member -NotePropertyName ConfigPath -NotePropertyValue $ConfigPath -Force
    $cfg | Add-Member -NotePropertyName ConfigFileName -NotePropertyValue (Split-Path -Leaf $ConfigPath) -Force
    return $cfg
}

function Get-Pulsar2ChipFlag {
    <#
    .SYNOPSIS
      Map AX630C silicon to the Pulsar2 --chip flag AX620E.
    #>
    param(
        [Parameter(Mandatory = $true)]$Config
    )
    $label = [string]$Config.chip_label
    if ($label -eq "AX630C") {
        return "AX620E"
    }
    if ($Config.chip_flag) {
        return [string]$Config.chip_flag
    }
    throw "Set chip_flag in config.json"
}
