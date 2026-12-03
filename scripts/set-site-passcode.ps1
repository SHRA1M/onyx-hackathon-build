# Final order 41: writes ONYX_SITE_PASSCODE into a .env (gitignored), asked for in a small window with hidden typing.
# Keeps every other line of the .env, backs the old one up first, never prints the passcode.
# Run from Claude Code:
#   ! powershell -ExecutionPolicy Bypass -File <this file> -EnvPath D:\Projects\engineering\onyx-hackathon-build\.env
# Refuses: under 8 characters, the two entries differ, or equal to ONYX_STAFF_PASSCODE in the same .env.
# -Value is for the script's own test on a throwaway .env only.
param(
    [string]$EnvPath = (Join-Path (Split-Path -Parent $PSScriptRoot) ".env"),
    [string]$Value = $null
)
$ErrorActionPreference = "Stop"

function Read-Passcode {
    Add-Type -AssemblyName System.Windows.Forms
    $form = New-Object System.Windows.Forms.Form
    $form.Text = "Mizan demo: site passcode"
    $form.Width = 420; $form.Height = 210; $form.StartPosition = "CenterScreen"; $form.TopMost = $true
    $label1 = New-Object System.Windows.Forms.Label
    $label1.Text = "Site passcode (8 characters or more, not the staff one):"; $label1.SetBounds(12, 12, 390, 20)
    $box1 = New-Object System.Windows.Forms.TextBox
    $box1.UseSystemPasswordChar = $true; $box1.SetBounds(12, 34, 380, 22)
    $label2 = New-Object System.Windows.Forms.Label
    $label2.Text = "Type it again:"; $label2.SetBounds(12, 64, 390, 20)
    $box2 = New-Object System.Windows.Forms.TextBox
    $box2.UseSystemPasswordChar = $true; $box2.SetBounds(12, 86, 380, 22)
    $ok = New-Object System.Windows.Forms.Button
    $ok.Text = "Save"; $ok.SetBounds(236, 124, 75, 26); $ok.DialogResult = [System.Windows.Forms.DialogResult]::OK
    $cancel = New-Object System.Windows.Forms.Button
    $cancel.Text = "Cancel"; $cancel.SetBounds(317, 124, 75, 26)
    $cancel.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
    $form.Controls.AddRange(@($label1, $box1, $label2, $box2, $ok, $cancel))
    $form.AcceptButton = $ok; $form.CancelButton = $cancel
    if ($form.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) {
        Write-Output "STOPPED: cancelled. .env not changed."
        exit 1
    }
    if ($box1.Text -cne $box2.Text) {
        Write-Output "STOPPED: the two entries differ. .env not changed. Run again."
        exit 1
    }
    return $box1.Text
}

if (-not (Test-Path $EnvPath)) {
    Write-Output "STOPPED: no .env at $EnvPath. Nothing changed."
    exit 1
}
if ([string]::IsNullOrEmpty($Value)) { $Value = Read-Passcode }
if ($Value.Length -lt 8) {
    Write-Output "STOPPED: the site passcode is under 8 characters. .env not changed."
    exit 1
}
if ($Value -match '[\r\n]' -or $Value -ne $Value.Trim()) {
    Write-Output "STOPPED: the site passcode starts or ends with a space, or holds a line break. .env not changed."
    exit 1
}
$old = [System.IO.File]::ReadAllLines($EnvPath)
$staff = $old | Where-Object { $_ -like "ONYX_STAFF_PASSCODE=*" } | Select-Object -First 1
if ($staff -and ($staff.Substring("ONYX_STAFF_PASSCODE=".Length) -ceq $Value)) {
    Write-Output "STOPPED: the site passcode equals the staff passcode; they must differ. .env not changed."
    exit 1
}
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
Copy-Item $EnvPath "$EnvPath.bak-$stamp"
$kept = @($old | Where-Object { $_ -notlike "ONYX_SITE_PASSCODE=*" })
$lines = $kept + @("ONYX_SITE_PASSCODE=$Value")
[System.IO.File]::WriteAllLines($EnvPath, $lines, (New-Object System.Text.UTF8Encoding($false)))

$check = [System.IO.File]::ReadAllLines($EnvPath)
$names = ($check | ForEach-Object { ($_ -split "=", 2)[0] }) -join ", "
$site = @($check | Where-Object { $_ -like "ONYX_SITE_PASSCODE=*" })
if ($site.Count -eq 1 -and $site[0].Length -gt "ONYX_SITE_PASSCODE=".Length + 7 -and $check.Count -eq $kept.Count + 1) {
    Write-Output "DONE: ONYX_SITE_PASSCODE saved in $EnvPath ($($Value.Length) characters, not shown). Keys now: $names. Old .env backed up as .env.bak-$stamp"
} else {
    Write-Output "FAILED: the check after writing did not hold. The old .env is at $EnvPath.bak-$stamp"
    exit 1
}
