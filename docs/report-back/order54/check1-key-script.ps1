$ErrorActionPreference = "Stop"
# 2026-12-03: the made-up key in this file was rewritten by order 44 v2's stop 4 ruling so the key scan passes. Nothing else changed.
$k = "sk-ant-"  # the made-up key's start, joined to its rest in each string below
$script = "D:\Projects\engineering\onyx-server\scripts\set-model-key.ps1"
$base = "C:\Users\SUPER\AppData\Local\Temp\claude\s\304765118892\scratchpad\o54"
$saved = Get-Clipboard -Raw
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Show-File($p) { [System.IO.File]::ReadAllText($p, $utf8).Replace("`n", "\n`n") }
try {
  # --- A: full .env, key line present ---
  $a = Join-Path $base "a\.env"
  $before = "ONYX_MODEL_BASE_URL=https://example.invalid/v1/`nONYX_MODEL=made-up-model`nONYX_MODEL_API_KEY=${k}MADEUP-OLD-0000000000000000000000`nONYX_STAFF_PASSCODE=made-up-staff-12c`n# made-up comment line`nONYX_SITE_PASSCODE=madeup-10c`nOTHER_MADE_UP=x y z`n"
  [System.IO.File]::WriteAllText($a, $before, $utf8)
  Write-Output "A before:"; Write-Output (Show-File $a)
  Set-Clipboard -Value "${k}MADEUP-NEW-1111111111111111111111111"
  & powershell -ExecutionPolicy Bypass -File $script -EnvPath $a
  Write-Output "A after:"; Write-Output (Show-File $a)
  $bl = $before.TrimEnd("`n") -split "`n"; $al = ([System.IO.File]::ReadAllText($a, $utf8)).TrimEnd("`n") -split "`n"
  $same = 0; $diff = @()
  for ($i = 0; $i -lt $bl.Count; $i++) { if ($bl[$i] -ceq $al[$i]) { $same++ } else { $diff += "line $($i+1): $($al[$i])" } }
  Write-Output "A: lines before $($bl.Count), after $($al.Count); unchanged $same; changed: $($diff -join ' | ')"
  $ab = [System.IO.File]::ReadAllBytes($a); $bb = $utf8.GetBytes($before)
  Write-Output "A: bytes before $($bb.Length), after $($ab.Length); CR bytes after $(@($ab | Where-Object { $_ -eq 13 }).Count); ends with LF $($ab[-1] -eq 10)"
  Write-Output "A: backups $(@(Get-ChildItem (Join-Path $base 'a') -Force -Filter '.env.bak-*').Count); backup equals before: $([System.IO.File]::ReadAllText((Get-ChildItem (Join-Path $base 'a') -Force -Filter '.env.bak-*')[0].FullName, $utf8) -ceq $before)"
  Write-Output "A: clipboard after the script: [$(Get-Clipboard -Raw)]"
  # --- B: no key line ---
  $b = Join-Path $base "b\.env"
  $beforeB = "ONYX_MODEL_BASE_URL=https://example.invalid/v1/`nONYX_MODEL=made-up-model`nONYX_STAFF_PASSCODE=made-up-staff-12c`nONYX_SITE_PASSCODE=madeup-10c`n"
  [System.IO.File]::WriteAllText($b, $beforeB, $utf8)
  Write-Output "B before:"; Write-Output (Show-File $b)
  Set-Clipboard -Value "${k}MADEUP-NEW-2222222222222222222222222"
  & powershell -ExecutionPolicy Bypass -File $script -EnvPath $b
  Write-Output "B after:"; Write-Output (Show-File $b)
  Write-Output "B: backups $(@(Get-ChildItem (Join-Path $base 'b') -Force -Filter '.env.bak-*').Count)"
} finally {
  if ($null -ne $saved) { Set-Clipboard -Value $saved; Write-Output "clipboard restored ($($saved.Length) characters)" } else { Write-Output "clipboard held no text before; left as the script set it" }
}
