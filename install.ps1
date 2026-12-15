# LayerFetch installer: user-local, no Store, no Winget, never modifies Layer.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$data = Join-Path $env:LOCALAPPDATA 'LayerFetch'
$layer = Join-Path $env:LOCALAPPDATA 'WiredWalls\current.bmp'
if (-not (Test-Path $layer)) { throw 'Layer is required. Install and start Layer, then choose a wallpaper before LayerFetch.' }
New-Item -ItemType Directory -Force -Path $data, (Join-Path $data 'bin') | Out-Null

function Get-VerifiedFile {
  param([string]$Uri,[string]$Hash,[string]$Target)
  if ($Hash -notmatch '^[a-fA-F0-9]{64}$') { throw "Unverified download refused: $Uri" }
  Invoke-WebRequest -UseBasicParsing -Uri $Uri -OutFile $Target
  $actual = (Get-FileHash $Target -Algorithm SHA256).Hash
  if ($actual -ine $Hash) { throw "SHA256 mismatch for $Uri" }
}
function Get-GitHubAsset {
  param([string]$Repository,[string]$Pattern,[string]$Target)
  $release = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repository/releases/latest" -Headers @{ 'User-Agent'='LayerFetch-installer' }
  $asset = @($release.assets | Where-Object { $_.name -match $Pattern }) | Select-Object -First 1
  if (-not $asset) { throw "No matching asset in official $Repository release" }
  if ($asset.digest -notmatch '^sha256:([a-fA-F0-9]{64})$') { throw "No SHA256 published for $($asset.name)" }
  Get-VerifiedFile -Uri $asset.browser_download_url -Hash $Matches[1] -Target $Target
}
function Install-ZipExecutable {
  param([string]$Zip,[string]$Name,[string]$Destination)
  $scratch = Join-Path $env:TEMP ('LayerFetch-'+[guid]::NewGuid().ToString('N'))
  try {
    Expand-Archive -LiteralPath $Zip -DestinationPath $scratch -Force
    $exe = Get-ChildItem -Path $scratch -Recurse -Filter $Name -File | Select-Object -First 1
    if (-not $exe) { throw "Executable not found in validated archive: $Name" }
    Copy-Item -LiteralPath $exe.FullName -Destination (Join-Path $Destination $Name) -Force
  } finally { Remove-Item $scratch -Force -Recurse -ErrorAction SilentlyContinue }
}
# Prefer an existing Python installation; do not assume Winget or the Store.
$python = $null
$localPython = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
if (Test-Path $localPython) { $python = $localPython }
foreach ($candidate in @('py','python')) {
  if ($python) { break }
  $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
  if (-not $cmd) { continue }
  try {
    $test = if ($candidate -eq 'py') { & py -3 -c 'import sys;print(sys.executable)' } else { & python -c 'import sys;print(sys.executable)' }
    if ($LASTEXITCODE -eq 0 -and (Test-Path $test)) { $python = $test.Trim(); break }
  } catch {}
}
if (-not $python) {
  Write-Host 'Python 3.12 not detected. Downloading the signed installer from python.org.'
  $installer = Join-Path $env:TEMP 'LayerFetch-python-3.12.10-amd64.exe'
  Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $installer
  $signature = Get-AuthenticodeSignature $installer
  if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'Python Software Foundation') {
    throw 'Python installer signature invalid'
  }
  $process = Start-Process -FilePath $installer -ArgumentList '/quiet InstallAllUsers=0 PrependPath=0 Include_pip=1' -Wait -PassThru
  if ($process.ExitCode -ne 0) { throw "Python setup failed: $($process.ExitCode)" }
  $python = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
  if (-not (Test-Path $python)) { throw 'Python installer did not create python.exe' }
}
$venv = Join-Path $data '.venv'
if (-not (Test-Path (Join-Path $venv 'Scripts\python.exe'))) { & $python -m venv $venv; if ($LASTEXITCODE -ne 0) { throw 'Virtualenv creation failed' } }
$pip = Join-Path $venv 'Scripts\python.exe'
& $pip -m pip install --disable-pip-version-check -r (Join-Path $root 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Python requirements installation failed' }

$tmp = Join-Path $env:TEMP 'layerfetch-fastfetch.zip'
Get-GitHubAsset -Repository 'fastfetch-cli/fastfetch' -Pattern '^fastfetch-windows-amd64\.zip$' -Target $tmp
Install-ZipExecutable -Zip $tmp -Name 'fastfetch.exe' -Destination (Join-Path $data 'bin')
Remove-Item $tmp -Force
# Pinned WezTerm archive: upstream publishes a separate .sha256 checksum.
$wezTag = '20240203-110809-5046fc22'
$wezName = "WezTerm-windows-$wezTag.zip"
$wezBase = "https://github.com/wezterm/wezterm/releases/download/$wezTag"
$checksumUrl = "$wezBase/$wezName.sha256"
$checksum = (Invoke-WebRequest -UseBasicParsing -Uri $checksumUrl).Content
if ($checksum -is [byte[]]) { $checksum = [Text.Encoding]::ASCII.GetString($checksum) }
if ($checksum -notmatch '([a-fA-F0-9]{64})') { throw 'Official WezTerm SHA256 checksum unavailable' }
$tmp = Join-Path $env:TEMP 'layerfetch-wezterm.zip'
Get-VerifiedFile -Uri "$wezBase/$wezName" -Hash $Matches[1] -Target $tmp
Install-ZipExecutable -Zip $tmp -Name 'wezterm-gui.exe' -Destination (Join-Path $data 'bin')
# WezTerm runs standalone from the verified archive, keep all DLLs and dependencies.
$wezStage = Join-Path $env:TEMP ('LayerFetch-wez-'+[guid]::NewGuid().ToString('N'))
try {
  Expand-Archive -LiteralPath $tmp -DestinationPath $wezStage
  $gui = Get-ChildItem $wezStage -Recurse -Filter 'wezterm-gui.exe' -File | Select-Object -First 1
  if (-not $gui) { throw 'Missing wezterm-gui.exe' }
  $portable = Split-Path -Parent $gui.FullName
  $dest = Join-Path $data 'wezterm'
  New-Item -ItemType Directory -Force -Path $dest | Out-Null
  Copy-Item -Path (Join-Path $portable '*') -Destination $dest -Recurse -Force
} finally {
  Remove-Item $wezStage -Force -Recurse -ErrorAction SilentlyContinue
  Remove-Item $tmp -Force -ErrorAction SilentlyContinue
}
& (Join-Path $root 'scripts\download-models.ps1') -Destination (Join-Path $data 'models')
if (-not (Test-Path (Join-Path $data 'config.json'))) {
  Copy-Item (Join-Path $root 'config\settings.example.json') (Join-Path $data 'config.json')
}
$launcher = Join-Path $data 'launch.ps1'
$launchContent = @'
$ErrorActionPreference = 'Stop'
$root = 'ROOT_REPLACED'
$data = Join-Path $env:LOCALAPPDATA 'LayerFetch'
$config = Get-Content (Join-Path $data 'config.json') -Raw | ConvertFrom-Json
$env:LAYERFETCH_SHELL = $config.shell
$env:LAYERFETCH_PANEL_ROWS = [string]$config.panel_rows
Set-Location $root
& (Join-Path $data 'wezterm\wezterm-gui.exe') --config-file (Join-Path $root 'config\wezterm.lua')
'@.Replace('ROOT_REPLACED',$root.Replace("'","''"))
[IO.File]::WriteAllText($launcher,$launchContent)
Write-Host 'LayerFetch installed. Launch with:' $launcher
Write-Host 'The original WallFetch and Layer installations were not changed.'
