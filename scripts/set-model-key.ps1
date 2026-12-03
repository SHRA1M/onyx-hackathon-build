# Writes the Claude API key from the clipboard into .env (gitignored). Never prints the key.
# Final order 54: changes the ONYX_MODEL_API_KEY line only (adds it if missing) and keeps every other line as it is,
# in order, line endings included, so the staff and site passcodes survive. ONYX_MODEL and ONYX_MODEL_BASE_URL are
# written only when missing, with the values the main folder's .env held on 2026-12-03.
# Run from Claude Code:  ! powershell -ExecutionPolicy Bypass -File D:\Projects\engineering\onyx-hackathon-build\scripts\set-model-key.ps1
# -EnvPath is for the script's own test on a throwaway .env only.
param(
    [string]$EnvPath = (Join-Path (Split-Path -Parent $PSScriptRoot) ".env")
)
$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot

$key = (Get-Clipboard -Raw)
if ($null -eq $key) { $key = "" }
$key = $key.Trim()
if (-not $key.StartsWith("sk-ant-")) {
    Write-Output "STOPPED: the clipboard does not hold a Claude API key (it should start with sk-ant-). Copy the key and run again. .env not changed."
    exit 1
}

$utf8 = New-Object System.Text.UTF8Encoding($false)
$old = @()
$nl = "`r`n"
$endsWithNewline = $true
if (Test-Path $EnvPath) {
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    Copy-Item $EnvPath "$EnvPath.bak-$stamp"
    Write-Output "Backed up the old .env to .env.bak-$stamp"
    $text = [System.IO.File]::ReadAllText($EnvPath, $utf8)
    if ($text.Length -gt 0) {
        $nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
        $endsWithNewline = $text.EndsWith("`n")
        if ($endsWithNewline) { $text = $text.Substring(0, $text.Length - $nl.Length) }
        $old = @($text -split [regex]::Escape($nl))
    }
}

$keyLine = "ONYX_MODEL_API_KEY=$key"
$found = $false
$lines = New-Object System.Collections.Generic.List[string]
foreach ($line in $old) {
    if ($line -like "ONYX_MODEL_API_KEY=*") {
        if (-not $found) { $lines.Add($keyLine); $found = $true }  # a second key line is dropped, never kept stale
    } else {
        $lines.Add($line)
    }
}
$added = @()
if (-not ($old | Where-Object { $_ -like "ONYX_MODEL_BASE_URL=*" })) {
    $lines.Add("ONYX_MODEL_BASE_URL=https://api.anthropic.com/v1/"); $added += "ONYX_MODEL_BASE_URL"
}
if (-not ($old | Where-Object { $_ -like "ONYX_MODEL=*" })) {
    $lines.Add("ONYX_MODEL=claude-sonnet-5-5"); $added += "ONYX_MODEL"
}
if (-not $found) { $lines.Add($keyLine); $added += "ONYX_MODEL_API_KEY" }

$out = ($lines -join $nl)
if ($endsWithNewline) { $out += $nl }
[System.IO.File]::WriteAllText($EnvPath, $out, $utf8)
Set-Clipboard -Value " "

$check = @(([System.IO.File]::ReadAllText($EnvPath, $utf8)).TrimEnd("`r", "`n") -split [regex]::Escape($nl))
$names = ($check | Where-Object { $_ -match '^[A-Za-z_][A-Za-z0-9_]*=' } | ForEach-Object { ($_ -split "=", 2)[0] }) -join ", "
$keys = @($check | Where-Object { $_ -like "ONYX_MODEL_API_KEY=*" })
$ok = ($keys.Count -eq 1) -and ($keys[0] -ceq $keyLine) -and ($check.Count -eq $lines.Count)
$ignored = (& git -C $repo check-ignore .env) -ne $null
Write-Output ("DONE: .env written, " + $check.Count + " lines, key length " + ($key.Length) + " characters. Clipboard cleared.")
Write-Output ("Keys now: " + $names + ". Added: " + $(if ($added) { $added -join ", " } else { "none" }) + ".")
Write-Output ("Check: one key line, the new one, every other line kept = " + $ok + "; .env ignored by git = " + $ignored)
if (-not $ok) { exit 1 }
