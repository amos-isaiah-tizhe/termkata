<# TermKata — one-command dev setup for Windows (PowerShell 5.1+ / 7).
   Usage: .\setup.ps1 [-Profile base|web|python|full] [-DryRun] [-Doctor] [-GitName N -GitEmail E] #>
param([ValidateSet('base','web','python','full')][string]$Profile='base', [switch]$DryRun, [switch]$Doctor, [string]$GitName='', [string]$GitEmail='')
$ErrorActionPreference = 'Stop'
function Say($m) { Write-Host "==> $m" -ForegroundColor Green }
function Have($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Run($cmd) { if ($DryRun) { Write-Host "[dry-run] $cmd" } else { Invoke-Expression $cmd } }
function Show-Doctor {
  Say "Environment: Windows $([Environment]::OSVersion.Version)"
  foreach ($t in 'git','node','npm','python','pip','ssh','winget') {
    if (Have $t) { Write-Host ("  ok      {0}" -f $t) } else { Write-Host ("  MISSING {0}" -f $t) -ForegroundColor Yellow }
  }
  if (Test-Path "$HOME\.ssh\id_ed25519") { Write-Host '  ok      ssh key' } else { Write-Host '  MISSING ssh key' -ForegroundColor Yellow }
}
if ($Doctor) { Show-Doctor; exit 0 }
if (-not (Have winget)) { throw 'winget not found. Install "App Installer" from the Microsoft Store.' }
function Install($id) { Say "Installing $id"; Run "winget install --id $id -e --accept-source-agreements --accept-package-agreements" }
Say "TermKata setup — Windows, profile: $Profile"
Install 'Git.Git'
if ($Profile -in 'web','full')    { Install 'OpenJS.NodeJS.LTS' }
if ($Profile -in 'python','full') { Install 'Python.Python.3.12' }
if ($GitName -and $GitEmail) { Say 'Configuring git identity'; Run "git config --global user.name '$GitName'"; Run "git config --global user.email '$GitEmail'" }
if ($GitEmail -and -not (Test-Path "$HOME\.ssh\id_ed25519")) {
  Say 'Generating SSH key'; New-Item -ItemType Directory -Force "$HOME\.ssh" | Out-Null
  Run "ssh-keygen -t ed25519 -C '$GitEmail' -f '$HOME\.ssh\id_ed25519' -N ''"
}
Say 'Done. Open a new terminal so PATH updates, then run: .\setup.ps1 -Doctor'
