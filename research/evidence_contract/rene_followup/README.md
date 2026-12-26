# RENE follow-up execution guide

Read [PROTOCOL.md](PROTOCOL.md) and [protocol.json](protocol.json) first. The phase-one commit fixes the plan. New empirical evidence requires a separate private lock. No new MIDV or v5/v6 results are claimed here. See [HANDOFF_VI.md](HANDOFF_VI.md) for the operator prompt.

## Environment and public checks

Run in PowerShell from the repository root, in a fresh worktree with Python 3.12. Use a short local path. Use an isolated environment to preserve existing experiments. Do not overwrite a previous study directory. Substitute actual private directories below. The study code reads G13 pins from this checkout. It never downloads study assets.

```powershell
$F = 'research/evidence_contract/rene_followup'
$M = 'research.evidence_contract.rene_followup'
$Private = 'D:\RENE_private'
$InputDir = Join-Path $Private 'enrollment01'
$Assets = Join-Path $Private 'assets'
$Work = Join-Path $Private 'execution01'
$Check = Join-Path $Private 'public_recheck01'
py -3.12 -m venv "$Private\venv"
$Py = "$Private\venv\Scripts\python.exe"
& $Py -m pip install -r "$F/requirements.txt"
& $Py -m pip check
& $Py -m "$M.verify"
& $Py -m unittest -v "$M.test_followup" research.evidence_contract.novelty_expansion.test_codh_core
& $Py -m "$M.power" --out $Check
& $Py -m "$M.historical" --out $Check
git diff --no-index --exit-code -- "$F/planning" $Check
```

SHA256SUMS fixes code, protocol, planning outputs and key historical inputs relative to the repository root. Compare it to the trusted commit. The CLI checks it before each action. The local enrollment digest is a separate record.

Check the exit code after each native command. In Bash use the same module names and an isolated Python 3.12 interpreter. One test uses the default bundled RapidOCR reader on rendered text. Other integration tests substitute deterministic reader doubles and temporary mock assets. The CLI test's completion message is local to a temporary test directory. These tests do not certify availability of the study models.

## Private input specification

Supply a directory with the exact G13 assets latin_PP-OCRv5_rec_mobile.onnx, v6_rec.onnx and v6_rec.yml, using authorized copies. The G13 asset hashes and bundled detector hash are checked before a run. The v6 dictionary is derived in a temporary directory. Use the prescribed environment for inference and for computing pixel hashes. Record any differences from the historical host. The detector is the CPU RapidOCR 1.4.4 bundled PP-OCRv4 text detector.

Keep the inputs and work directory outside the checkout or in the ignored research/private_outputs/ directory. Use UTF-8 without BOM. Use a distinct study directory per scope. Source JSONL uses one JSON object per line, no blank lines. The following syntax examples are fictitious. Never use these example identifiers or simulated cases as evidence.

- study.json declares the scope, authorization and completeness of the earlier-use ledger. Set booleans only when documented. Choose new_templates, new_documents or timing_only using the protocol.
- provenance.md documents dataset version, rights, acquisition, sampling frame, source aliases, exposure coverage, near-duplicate checks, excluded records, annotation provenance and host conditions. Preserve supporting records locally.
- history.source.jsonl covers **all** earlier exposures, including development, pilot, diagnostic and prospective data. Include key fields and original files. If an independently established ledger already provides the same six identifiers and hashes, it may be installed as history.jsonl directly.
- frames.source.jsonl contains only eligible study frames selected without predictions. Use full-frame BGR image coordinates with no EXIF rotation. Both card and field quads are top left, top right, bottom right, bottom left. Identifiers are stable across all sources, lowercase ASCII letters and digits with internal dots, underscores or hyphens. Use opaque IDs rather than transcriptions. Field origin is official or blind_adjudication.
- All image paths resolve within the private input directory. Preserve read-only originals. Staging local copies is allowed where the dataset terms permit. Preparation sorts the supplied frames and fields, attaches SHA-256 for encoded bytes and for shape plus decoded pixels, and creates a new file. The operator must document the original candidate list and minimum-hash selection. The checker cannot detect concealed aliases, establish consent, infer completeness of private history or verify human independence.

Example study.json

```json
{"scope":"new_templates","authorized_mock_data":true,"history_complete":true}
```

Example history.source.jsonl

```json
{"frame":"old-f","clip":"old-c","document":"old-d","template":"old-t","image":"prior/001.png"}
```

Example frames.source.jsonl

```json
{"frame":"new-f","clip":"new-c","document":"new-d","template":"new-t","image":"mobile/001.png","card":[[2,2],[620,2],[620,380],[2,380]],"fields":[{"key":"field1","text":"SAMPLE123","quad":[[40,40],[210,40],[210,78],[40,78]],"origin":"official","independent":true}]}
```

For timing_only use permitted benchmark images. Omit history and the history preparation command. Field keys and geometry still apply, reference text and origin can be omitted. This mode never produces accuracy, stress or triage evidence.

## Preflight and run

```powershell
& $Py -m "$M.run" prepare --input $InputDir --which history
& $Py -m "$M.run" prepare --input $InputDir --which frames
& $Py -m "$M.run" audit --input $InputDir
& $Py -m "$M.run" lock --input $InputDir --assets $Assets --work $Work
```

On audit failure, resolve the underlying provenance issue before locking. Store the printed 64-character digest in a separate pre-inference record with commit ID, time, scope, source list and any deviations. Copy that recorded digest to the next command. The lock binds the actual input bytes via their verified manifests. It is a change check and needs a trustworthy external record to establish timing. The working directory must be new. An existing STARTED file blocks repeat inference. After a failure retain the incomplete directory and assess exposure before any retry.

```powershell
$Receipt = '<recorded digest>'
& $Py -m "$M.run" run --input $InputDir --assets $Assets --work $Work --receipt $Receipt
if ($LASTEXITCODE -ne 0) { throw 'Run failed' }
$Files = Get-Content -Raw "$Work/COMPLETE.json" | ConvertFrom-Json
foreach ($Item in $Files.PSObject.Properties) {
    $Actual = (Get-FileHash -Algorithm SHA256 "$Work/aggregates/$($Item.Name)").Hash
    if ($Actual -ne $Item.Value) { throw "Hash mismatch for $($Item.Name)" }
}
```

The run verifies the receipt, checks input hashes again, measures P4 and, when eligible, evaluates P0/P2/P3. No raw OCR output is saved by the runner. A valid completion has nine aggregate files or three in timing_only. Review count consistency, privacy and receipts before considering release. Keep the lock, raw manifests, private command logs, images, ground truth, environment paths, machine identifiers and weights off GitHub.

- results.json gives primary, detector and matched-panel counts and triage. The matched subset is diagnostic. No interval is computed for unsupported rows.
- guard.json records every candidate severity. The natural row is the only unmodified comparison. The sign for loss is old accuracy minus new accuracy.
- timing.json records host information and standalone latency. The calls column counts timed invocations of each mode, not internal probes.
- CSV and TeX files are aggregate table rows. The first TeX comment lists column order. Missing quantities use a dash. JSON is the authoritative full report. These tables are separate from v6.
- planning/historical.json summarizes the retrospective screen. The full 80 comparisons are in the matching CSV and TeX. planning/power.json contains all 18 planning scenarios.
