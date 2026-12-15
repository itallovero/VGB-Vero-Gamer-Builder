<#
.SYNOPSIS
  VGB - Vero Gamer Builder - uninstall (Windows). Mesmas opcoes de install.ps1; -Purge apaga sem backup.
.EXAMPLE
  irm https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main/installers/uninstall.ps1 | iex
#>
$ErrorActionPreference = 'Stop'
$env:VGB_COMMAND = 'uninstall'
if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot 'install.ps1'))) {
  & (Join-Path $PSScriptRoot 'install.ps1') @args
} else {
  $repo = if ($env:VGB_REPO) { $env:VGB_REPO } else { 'itallovero/VGB-Vero-Gamer-Builder' }
  $ref = if ($env:VGB_REF) { $env:VGB_REF } else { 'main' }
  $code = (Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/$repo/$ref/installers/install.ps1").Content
  & ([scriptblock]::Create($code)) @args
}
if ($PSCommandPath) { exit $LASTEXITCODE }
