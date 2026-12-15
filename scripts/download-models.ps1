# Download verified third-party model data. No locally copied models are distributed.
[CmdletBinding()]
param([string]$Destination = (Join-Path $env:LOCALAPPDATA 'LayerFetch\models'))
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
New-Item -ItemType Directory -Force -Path $Destination | Out-Null
$models = @(
  @{
    Name = 'face.onnx'
    Url = 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx'
    Sha256 = '8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4'
  },
  @{
    Name = 'anime.xml'
    Url = 'https://raw.githubusercontent.com/nagadomi/lbpcascade_animeface/master/lbpcascade_animeface.xml'
    Sha256 = '9376d30ac38db6bda2a68b88b3b76bbd7e6aa33af47f7f5c76bc88ca75f1ce30'
  }
)
foreach ($model in $models) {
  $target = Join-Path $Destination $model.Name
  if (Test-Path $target) {
    if ((Get-FileHash $target -Algorithm SHA256).Hash.ToLowerInvariant() -eq $model.Sha256) {
      Write-Host "Verified existing $($model.Name)"; continue
    }
    throw "Existing model has unexpected hash: $target"
  }
  $tmp = "$target.download"
  try {
    Invoke-WebRequest -UseBasicParsing -Uri $model.Url -OutFile $tmp
    $hash = (Get-FileHash $tmp -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hash -ne $model.Sha256) { throw "SHA256 mismatch for $($model.Name): $hash" }
    Move-Item -LiteralPath $tmp -Destination $target
    Write-Host "Verified $($model.Name)"
  } finally {
    Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
  }
}
