# Independent OCR · Windows runtime and fixed comparison

The owner authorized only the Tesseract 5 CLI and English and Russian fast models. The earlier [asset blocker](LOCAL_RESULTS.md) records the pre-installation state. This run uses the [existing development protocol](INDEPENDENT_OCR_RECOVERY_PROTOCOL.md) from the research checkout at `1e9e38a6ac3b23c37322837d4d2c24ba52c08246`.

## Software provenance

The [Tesseract installation guide](https://tesseract-ocr.github.io/tessdoc/Installation.html) points to [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki). Used its November 2024 x64 build from the [upstream 5.5.0 release](https://github.com/tesseract-ocr/tesseract/releases/tag/5.5.0), matching both URL and SHA-256 in the [Microsoft WinGet manifest](https://github.com/microsoft/winget-pkgs/blob/master/manifests/t/tesseract-ocr/tesseract/5.5.0.20241111/tesseract-ocr.tesseract.installer.yaml). Authenticode identified Universität Mannheim and reported a certificate validity-period error. No successful signature verification is claimed. The installer was never executed. An existing 7-Zip extracted the CLI, 56 runtime DLLs, TSV config and license into the ignored local workspace. No system PATH change, training tools or other language packs. CLI version output was tesseract v5.5.0.20241111 with Leptonica 1.85.0. Language inventory reported exactly eng and rus.

Tesseract's bundled LICENSE and the [official fast model repository](https://github.com/tesseract-ocr/tessdata_fast/tree/87416418657359cb625c412a48b6e1d6d41c29bd) identify Apache-2.0. Both model hashes match the protocol. Third-party libraries retain their own licenses. No software binaries, fonts, model data or images are redistributed.

| Object | SHA-256 |
|---|---|
| [x64 package](https://github.com/tesseract-ocr/tesseract/releases/download/5.5.0/tesseract-ocr-w64-setup-5.5.0.20241111.exe) | f3fc4236425b690c8be756f35793f77394ee004be0a6460a440c754d892f68bc |
| tesseract.exe | ccd044d6cf16eaaad151260e1fcc5e3e1504cd1b8644e940b4f7ae3e315dd0d3 |
| DLL chain, SHA-256 of concatenated raw SHA-256 digests in lower-case filename order | f24358852b7bf2b1843a7e8dc165fc1b230933d4791dcd9d92c9555f4856eaf9 |
| tessdata/configs/tsv | 59d079bb75d8b3d7c839a3564580cb559e362c93a9d70f234e421c0c3e767e04 |
| doc/LICENSE | cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30 |
| eng.traineddata | 7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2 |
| rus.traineddata | e16e5e036cce1d9ec2b00063cf8b54472625b9e14d893a169e2b0dedeb4df225 |
| Local Arial test font | edfbd22a3d088fc2f5d7c79b8c9c732df6dc878a60f0a80be0f92a3c7a634404 |

The unchanged [preflight](tesseract_preflight.py) ran 24 subprocess calls with 12 successful geometry assertions. Both generic literals were supported on 4/8 original and 8/8 selected panels. The [Windows smoke receipt](windows_smoke_aggregate.json) uses a different installed font from the cloud test. These panels measure runtime behavior only.

## Execution choices before scoring

* There are no archived rectified-pixel fingerprints in the development reader checkpoints. Use original SHA-256 verified images, EXIF display orientation, RGB, native resolution. This is a system-level comparison. The modular arms share predicted geometry and the independent reader sees the raw frame. Quality flags remain fixed.
* The [runtime](runtime.py) validates both manifests, image and cross-reader joins, checkpoint chains, geometry modes and historical Cyrillic fallback. It skips each manifest's reference span and seals predictions before [evaluation](evaluate.py). All new TSV results remain private. Separate line and word inputs use the same single pass, native view coordinates and the frozen combined-domain adapter. Inverse boxes are provenance only. Three concurrent workers, one OpenMP thread per call, 90-second timeout. Durations cover CLI launch through completion including TSV transfer, excluding PNG encoding, binding, and scoring. Summed durations can overlap.
* For each PSM independently, compare standalone upright, then triggered overlays on frozen and chronological-extrema outputs. Use either upright alone or the highest mean line confidence rounded to eight decimals, with first tie in 0, 90, 270 order and empty score zero. Preserve all prior values. No selection among PSMs or token units by ground truth. Only the 15 number triggers get additional angles. Costs for alternative configurations count shared passes once.
* Common quality and schema plus the historical seven-type conditional completeness requirement apply throughout. Mandatory presence for all three fields is limited to that external type set. A complete capture has every eligible field correct under the unmodified scorer. Report both distinct IDs with a recovered capture and IDs where both captures are correct. For overlays, change counts use the named parent. Raw standalone change counts use frozen completeness.
* Exact spans retain interword spaces and cannot cross TSV lines. Relaxed case or whitespace matches and retrospective any-view counts are diagnostics. The strict binding screen counts physical IDs with an exact span and no correct number binding on either capture under any tested view or grouping.
* After sealing, the [oracle](oracle.py) uses only author number polygons and template orientation for crop selection. Verify projection before using orientation. Warp to field axes with minimum short edge 48 pixels and 12 pixels of white padding, single-line PSM 7. For a vertical field allow one extra inverse rotation using the [author convention](https://arxiv.org/pdf/2107.00396#page=3). No string participates in selecting geometry or angles. Never feed crops into an admission.

## Local replay

Run from the research root with the existing authorized development cache and verified private runtime under `research/evidence_contract/local/g13/independent_ocr/bin`. Keep the package as `setup.exe` in its parent, the two models under `bin/tessdata`, and the Windows preflight output as `smoke.json` in the parent. Only the first execution needs the preflight and runtime commands.

```powershell
$m = 'research.evidence_contract.g13.extension.independent_ocr'
$py = '.venv/Scripts/python.exe'
$l = 'research/evidence_contract/local/g13/independent_ocr'
& $py -B -m unittest -v "$m.test_recovery"
& $py -B -m "$m.tesseract_preflight" --font C:/Windows/Fonts/arial.ttf --tesseract "$l/bin/tesseract.exe" --tessdata "$l/bin/tessdata" > "$l/smoke.json"
& $py -B -m "$m.runtime"
& $py -B -m "$m.evaluate"
& $py -B -m "$m.evaluate" --check
```

The final command requires the sealed checkpoints including oracle calls and performs no new OCR. Timings belong to the original calls. Independent fresh timings will differ.
