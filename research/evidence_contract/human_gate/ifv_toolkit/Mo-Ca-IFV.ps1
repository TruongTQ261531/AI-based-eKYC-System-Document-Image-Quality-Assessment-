param(
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-f]{64}$')][string]$OwnerFingerprint,
    [string]$PythonExe,
    [switch]$PreflightOnly
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'IFV-Common.ps1')
$action = if ($PreflightOnly) { 'preflight' } else { 'open-cases' }
Invoke-IFV $action $OwnerFingerprint $PythonExe
