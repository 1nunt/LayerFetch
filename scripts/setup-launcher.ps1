[CmdletBinding()]
param([string]$ShortcutDirectory = [Environment]::GetFolderPath("DesktopDirectory"))
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$data = Join-Path $env:LOCALAPPDATA 'LayerFetch'
$launcher = Join-Path $data 'launch.ps1'
$source = @"
param([ValidateSet('cmd','powershell')][string]`$Shell)
`$ErrorActionPreference = 'Stop'
`$root = '$($root.Replace("'","''"))'
`$data = `$PSScriptRoot
`$cfg = Get-Content (Join-Path `$data 'config.json') -Raw | ConvertFrom-Json
`$env:LAYERFETCH_SHELL = if (`$Shell) { `$Shell } else { `$cfg.shell }
`$env:LAYERFETCH_PANEL_ROWS = [string]`$cfg.panel_rows
`$lua = Join-Path `$root 'config\wezterm.lua'
Start-Process -FilePath (Join-Path `$data 'wezterm\wezterm-gui.exe') -ArgumentList ('--config-file "' + `$lua + '" start --always-new-process') -WorkingDirectory `$HOME
"@
Set-Content -LiteralPath $launcher -Value $source -Encoding UTF8
New-Item -ItemType Directory -Path $ShortcutDirectory -Force | Out-Null
$ws = New-Object -ComObject WScript.Shell
foreach ($shell in 'PowerShell','CMD') {
  $path = Join-Path $ShortcutDirectory "LayerFetch - $shell.lnk"
  $link = $ws.CreateShortcut($path)
  $link.TargetPath = Join-Path $PSHOME 'powershell.exe'
  $link.Arguments = '-NoProfile -WindowStyle Hidden -ExecutionPolicy RemoteSigned -File "' + $launcher + '" -Shell ' + $shell.ToLowerInvariant()
  $link.WorkingDirectory = $HOME
  $link.IconLocation = (Join-Path $data 'wezterm\wezterm-gui.exe') + ',0'
  $link.Save()
}
