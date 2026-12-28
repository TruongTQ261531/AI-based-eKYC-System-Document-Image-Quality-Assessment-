param([Parameter(Mandatory=$true)][string]$Checkout,[switch]$OCR,[string]$PythonVersion="3.11")
$ErrorActionPreference = "Stop"
$source = (Resolve-Path -LiteralPath $Checkout).Path
$job = Join-Path $env:LOCALAPPDATA ("rene12-" + [guid]::NewGuid())
$envDir = Join-Path $job "env"
$out = Join-Path $job "result"
py "-$PythonVersion" -m venv $envDir
if ($LASTEXITCODE) { throw "Python environment" }
$exe = Join-Path $envDir "Scripts\python.exe"
& $exe -m pip install --only-binary=:all: -r (Join-Path $PSScriptRoot "requirements.lock")
if ($LASTEXITCODE) { throw "Installation" }
& $exe -m pip check
if ($LASTEXITCODE) { throw "Dependencies" }
& $exe -B (Join-Path $PSScriptRoot "test_view.py")
if ($LASTEXITCODE) { throw "View checks" }
$options = @()
if ($OCR) { $options += "--ocr" }
& $exe -B (Join-Path $PSScriptRoot "recover.py") $source $out @options
if ($LASTEXITCODE) { throw "Check private workspace" }
Get-FileHash -LiteralPath (Join-Path $out "return12.zip") -Algorithm SHA256
