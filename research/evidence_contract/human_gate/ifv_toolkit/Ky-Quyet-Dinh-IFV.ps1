param(
    [Parameter(Mandatory)][ValidateRange(1,28)][int]$Case,
    [Parameter(Mandatory)][ValidateSet('REJECT','UNRESOLVED')][string]$Disposition,
    [Parameter(Mandatory)][string]$Rationale,
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-f]{64}$')][string]$OwnerFingerprint,
    [string]$PrivateDir = (Join-Path $env:LOCALAPPDATA 'EkycPrivateKeys'),
    [string]$PythonExe
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'IFV-Common.ps1')
$out = Join-Path $PSScriptRoot ('decision-ifv-{0:D2}.json' -f $Case)
if (Test-Path -LiteralPath $out) { throw "Decision file already exists: $out" }
$reason = Get-IFVFile $Rationale
$key = Get-IFVFile (Join-Path $PrivateDir 'ADJUDICATOR.key.pem')
$signArgs = @('--case', "$Case", '--disposition', $Disposition.ToUpperInvariant(), '--rationale', $reason, '--key', $key)
Invoke-IFV 'adjudicate' $OwnerFingerprint $PythonExe $signArgs
