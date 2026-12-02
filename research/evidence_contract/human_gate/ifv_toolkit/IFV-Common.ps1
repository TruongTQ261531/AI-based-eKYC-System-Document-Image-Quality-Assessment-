function Get-IFVFile([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Required file missing: $Path"
    }
    (Resolve-Path -LiteralPath $Path).ProviderPath
}

function Invoke-IFV([string]$Action, [string]$Fingerprint, [string]$Python, [string[]]$Extra = @()) {
    $root = $PSScriptRoot
    foreach ($name in @('ifv_round1_offline.py', 'authority_offline.py', 'strict.py',
                        'adjudication_handoff.json', 'access_signed.json',
                        'OWNER-CLOSURE.public.json', 'ADJUDICATOR.public.json',
                        'IFV_RIGHTS_SCOPE_PROPOSED_VI.md')) {
        $null = Get-IFVFile (Join-Path $root $name)
    }
    if ($Python) {
        $Python = Get-IFVFile $Python
    } else {
        $cmd = Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue
        if (-not $cmd) { throw 'Supply -PythonExe with the path to Python 3.11+ with cryptography installed.' }
        $Python = $cmd.Source
    }
    & $Python -B -X utf8 (Join-Path $root 'ifv_round1_offline.py') $Action --workspace $root --owner-fingerprint $Fingerprint @Extra
    if ($LASTEXITCODE -ne 0) { throw "IFV $Action failed (exit $LASTEXITCODE). See the validation error above." }
}
