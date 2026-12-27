#Requires -Version 5.1
# Dot-source this file, then call Select-LlmProfile.

function Get-LlmOverlayFiles {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Root
    )
    $found = New-Object System.Collections.Generic.List[string]
    foreach ($item in @(Get-ChildItem -LiteralPath $Root -Force -File -Filter ".env.*")) {
        $name = $item.Name
        if ($name -eq ".env.example" -or $name.EndsWith(".example")) {
            continue
        }
        if ($name -notmatch '^\.env\.([A-Za-z0-9_-]+)$') {
            continue
        }
        [void]$found.Add($Matches[1].ToLowerInvariant())
    }
    return @($found | Sort-Object)
}

function Select-LlmProfile {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Root,
        [string]$Requested = ""
    )
    $available = @(Get-LlmOverlayFiles -Root $Root)
    if ($Requested -ne "") {
        $choice = $Requested.Trim().ToLowerInvariant()
        if ($available -notcontains $choice) {
            throw "Unknown LLM profile '$Requested'. Available: $($available -join ', ')"
        }
        return $choice
    }
    if ($available.Count -eq 0) {
        return ""
    }
    if ($available.Count -eq 1) {
        return $available[0]
    }
    if ([Console]::IsInputRedirected) {
        throw "Pass -LlmProfile with one of: $($available -join ', ')"
    }
    Write-Host ""
    Write-Host "LLM backend:"
    for ($i = 0; $i -lt $available.Count; $i++) {
        Write-Host ("  {0}) {1}" -f ($i + 1), $available[$i])
    }
    $raw = Read-Host "Choice"
    $index = 0
    if (-not [int]::TryParse($raw, [ref]$index)) {
        throw "Invalid choice: $raw"
    }
    if ($index -lt 1 -or $index -gt $available.Count) {
        throw "Invalid choice: $raw"
    }
    return $available[$index - 1]
}
