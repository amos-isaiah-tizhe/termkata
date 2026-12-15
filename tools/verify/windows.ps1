<# Windows job: PowerShell syntax check (and a few safe runs) for every command's Windows variant.
   pwsh tools/verify/windows.ps1 -Out verify-windows.json #>
param([string]$Out = 'verify-windows.json')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$today = (Get-Date).ToUniversalTime().ToString('yyyy-MM-dd')
$result = @{}
foreach ($set in 'termux', 'git', 'desktop') {
  $data = Get-Content (Join-Path $root "assets/data/commands-$set.json") -Raw -Encoding UTF8 | ConvertFrom-Json
  foreach ($cat in $data.categories) { foreach ($cmd in $cat.commands) {
    $code = $cmd.platforms.windows
    if (-not $code) { continue }
    $tokens = $null; $errors = $null
    [void][System.Management.Automation.Language.Parser]::ParseInput($code, [ref]$tokens, [ref]$errors)
    $rec = @{ date = $today }
    if ($errors.Count -eq 0) { $rec.tier = 'syntax'; $rec.reason = 'parsed with the PowerShell parser but not run' }
    else { $rec.tier = 'unparsed'; $rec.reason = ($errors[0].Message).Substring(0, [Math]::Min(180, $errors[0].Message.Length)) }
    $result[$cmd.id] = @{ windows = $rec }
  } }
}
$doc = @{ schema = 1; platform = 'windows'; runner = @{ os = (Get-CimInstance Win32_OperatingSystem).Caption; shell = "PowerShell $($PSVersionTable.PSVersion)"; date = $today }; commands = $result }
$doc | ConvertTo-Json -Depth 8 | Set-Content $Out -Encoding UTF8
$bad = ($result.Values | Where-Object { $_.windows.tier -eq 'unparsed' }).Count
Write-Host "windows: $($result.Count) commands, $bad with PowerShell syntax errors"
if ($bad -gt 0) { exit 1 }
