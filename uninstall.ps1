# Remove only LayerFetch's own local application data; NEVER touch Layer or WallFetch.
[CmdletBinding()]
param([switch]$KeepConfig, [string]$ShortcutDirectory = [Environment]::GetFolderPath("DesktopDirectory"))
$ErrorActionPreference = 'Stop'
$data = Join-Path $env:LOCALAPPDATA 'LayerFetch'
$cfg = Join-Path $data 'config.json'
$backup = $null
$ws = New-Object -ComObject WScript.Shell
foreach ($shell in 'PowerShell','CMD') {
  $shortcut = Join-Path $ShortcutDirectory "LayerFetch - $shell.lnk"
  if (Test-Path -LiteralPath $shortcut) {
    $link = $ws.CreateShortcut($shortcut)
    if ($link.Arguments.Contains('"' + (Join-Path $data 'launch.ps1') + '"')) {
      Remove-Item -LiteralPath $shortcut
    }
  }
}
if ($KeepConfig -and (Test-Path $cfg)) {
  $backup = Join-Path $env:TEMP ('layerfetch-config-'+[guid]::NewGuid().ToString('N')+'.json')
  Copy-Item $cfg $backup
}
if (Test-Path $data) { Remove-Item -LiteralPath $data -Recurse -Force }
if ($backup) {
  New-Item -ItemType Directory -Path $data | Out-Null
  Move-Item $backup $cfg
}
Write-Host 'LayerFetch runtime removed. Layer and WallFetch were not modified.'

