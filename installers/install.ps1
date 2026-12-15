<#
.SYNOPSIS
  VGB — Vero Gamer Builder · installer bootstrap (Windows PowerShell 5.1+ / PowerShell 7+)
.EXAMPLE
  irm https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main/installers/install.ps1 | iex
.EXAMPLE
  .\installers\install.ps1 -Scope project -ProjectDir C:\Jogos\MeuJogo
.NOTES
  Não exige administrador. Opções também aceitas por variáveis de ambiente (úteis com irm | iex):
  VGB_COMMAND, VGB_SCOPE, VGB_PROJECT_DIR, VGB_TAG, VGB_OFFLINE, VGB_CORE_ONLY=1, VGB_REPO, VGB_REF.
#>
param(
  [ValidateSet('install', 'update', 'uninstall', 'restore', 'status')]
  [string]$Command = $(if ($env:VGB_COMMAND) { $env:VGB_COMMAND } else { 'install' }),
  [ValidateSet('global', 'project')]
  [string]$Scope = $(if ($env:VGB_SCOPE) { $env:VGB_SCOPE } else { 'global' }),
  [string]$ProjectDir = $env:VGB_PROJECT_DIR,
  [string]$Tag = $env:VGB_TAG,
  [string]$Offline = $env:VGB_OFFLINE,
  [string]$Source = '',
  [switch]$CoreOnly,
  [switch]$NoReindex,
  [switch]$Purge,
  [string]$Repo = $(if ($env:VGB_REPO) { $env:VGB_REPO } else { 'itallovero/VGB-Vero-Gamer-Builder' }),
  [string]$Ref = $(if ($env:VGB_REF) { $env:VGB_REF } else { 'main' })
)
$ErrorActionPreference = 'Stop'
Remove-Item Env:VGB_COMMAND -ErrorAction SilentlyContinue  # não deixa o comando "grudar" na sessão
function Exit-Vgb([int]$Code) {
  # Com "irm ... | iex" não há arquivo de script: 'exit' fecharia a janela do usuário.
  if ($PSCommandPath) { exit $Code }
  $global:LASTEXITCODE = $Code
  if ($Code -ne 0) { throw "VGB: o instalador terminou com código $Code." }
}
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

function Find-Python {
  foreach ($cand in @(@('py', '-3'), @('python'), @('python3'))) {
    if (-not (Get-Command $cand[0] -ErrorAction SilentlyContinue)) { continue }
    $pre = @(); if ($cand.Count -gt 1) { $pre = $cand[1..($cand.Count - 1)] }
    try {
      & $cand[0] @pre -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>$null | Out-Null
      if ($LASTEXITCODE -eq 0) { return , $cand }
    } catch { }
  }
  return $null
}

$py = Find-Python
if (-not $py) {
  Write-Host '[VGB] Python 3.10+ é necessário. Instale com:  winget install Python.Python.3.12  (ou https://www.python.org/downloads/)' -ForegroundColor Yellow
  Exit-Vgb 1; return
}
$pyExe = $py[0]; $pyPre = @(); if ($py.Count -gt 1) { $pyPre = $py[1..($py.Count - 1)] }

$installer = $null
if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot 'vgb_installer.py'))) {
  $installer = Join-Path $PSScriptRoot 'vgb_installer.py'
} else {
  $tmpDir = Join-Path ([IO.Path]::GetTempPath()) ("vgb-" + [Guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Path $tmpDir | Out-Null
  $installer = Join-Path $tmpDir 'vgb_installer.py'
  Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/$Repo/$Ref/installers/vgb_installer.py" -OutFile $installer
}

$argv = @($installer, $Command, '--scope', $Scope, '--repo', $Repo)
if ($ProjectDir) { $argv += @('--project-dir', $ProjectDir) }
if ($Tag) { $argv += @('--tag', $Tag) }
if ($Offline) { $argv += @('--offline', $Offline) }
if ($Source) { $argv += @('--source', $Source) }
if ($CoreOnly -or $env:VGB_CORE_ONLY -eq '1') { $argv += '--core-only' }
if ($NoReindex) { $argv += '--no-reindex' }
if ($Purge) { $argv += '--purge' }

$env:VGB_REF = $Ref
$env:PYTHONIOENCODING = 'utf-8'
& $pyExe @pyPre @argv
$code = $LASTEXITCODE
if ($tmpDir) { Remove-Item -Recurse -Force $tmpDir -ErrorAction SilentlyContinue }
Exit-Vgb $code
