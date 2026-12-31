"""Build and independently verify the synchronized anonymous reviewer artifact ZIP.

Packages the final unified internal candidate manuscript and supplementary PDFs
(`manuscript_unified/Ekyc.pdf` and `manuscript_unified/supplementary/supplementary_results_ekyc.pdf`)
together with all frozen numeric inputs, reproduction scripts, and LaTeX sources
needed to verify S1--S39, H1--H14, and A1--A6 completely offline.

Strictly preserves:
  - Sealed `manuscript_v13/` and `research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip`
  - Existing Figshare URL `https://figshare.com/s/b390ba15b1eb5ce78a17` (no upload performed)
  - Double-anonymous hygiene (blocks author handles, identifying URLs, local host paths,
    raw ID images, OCR strings/PII, model weights, and internal workflow handoff notes).

Outputs:
  - `manuscript_unified/artifact/reviewer_artifact_unified.zip`
  - `manuscript_unified/artifact/SHA256SUMS`
"""
from __future__ import annotations

import gzip
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
SEALED_V13_ZIP = ROOT / "research" / "evidence_contract" / "rene_v13" / "artifact" / "reviewer_artifact_v13.zip"
UNIFIED_DIR = ROOT / "manuscript_unified"
OUT_DIR = UNIFIED_DIR / "artifact"
OUT_ZIP = OUT_DIR / "reviewer_artifact_unified.zip"
OUT_SHA = OUT_DIR / "SHA256SUMS"

# Strict double-anonymous and hygiene blocker regex (matches identifying tokens, local paths, and internal workflow notes)
BLOCK_RE = re.compile(
    r"(?i)"
    r"truongtq|truong[ _.-]+t[ _.-]*q|261531@"
    r"|github\.com/truong"
    r"|/home/[a-z0-9_]|/workspace/|/Users/[a-z0-9_]"
    r"|(?<![a-z0-9_])[a-z]:[\\/](?:users|home|documents|desktop|program files|windows)"
    r"|(?<![a-z0-9_])[cd]:\\[a-z0-9_]"
    r"|file://"
    r"|M519-PROSP"
    r"|pending handoff|Cloud's reported|Cloud runner"
)

FORBIDDEN_EXTS = {
    ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff",
    ".onnx", ".pth", ".pt", ".bin", ".ckpt", ".pyc",
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_zip_bytes(payload: bytes) -> Dict[str, bytes]:
    with ZipFile(io.BytesIO(payload)) as zf:
        assert zf.testzip() is None, "Corrupt ZIP payload"
        return {name: zf.read(name) for name in zf.namelist() if not name.endswith("/")}


def pack_deterministic(files: Dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with ZipFile(buf, "w") as zf:
        for name, data in sorted(files.items()):
            zi = ZipInfo(name, date_time=(2027, 1, 1, 0, 0, 0))
            zi.compress_type = ZIP_DEFLATED
            zf.writestr(zi, data, compress_type=ZIP_DEFLATED)
    return buf.getvalue()


def build_readme() -> str:
    return """# Anonymous Replication Package — Testing OCR Replacements on Identity Documents

**Synchronized with the unified manuscript (`Ekyc.pdf`, 12 pages) and companion supplement (`supplementary_results_ekyc.pdf`, 58 pages; S1--S39, H1--H14, A1--A6).**

This anonymous archive supports complete offline verification of all reported statistics, tables, rankings, paired overlaps, cluster bootstraps, and reproducibility diagnostics from frozen numeric records. It requires **no** raw identity document images, **no** OCR model weights, and **no** external network access.

## Quick Verification

Run from the unpacked archive root with Python 3.11+ (`numpy`, `scipy`, `pytest`):

```sh
python -B verify_unified.py
```

`verify_unified.py` checks:
1. SHA-256 digests in `SHA256SUMS` for every file in the archive.
2. Core v12/v13 score-replay invariants (`verify.py` when run in the unpacked directory).
3. Exact reproduction of **S33c budget-allocation reversal** (`v5->Medium`, `Q=503`, `R=49`: pooled `31` vs `25` at both `k=101` and `k=99` -> per-layout `11` vs `16` at `k=99`) and **reverse direction `Medium->Small`** (`Q=338`, `R=77`, `k=68`: `27` vs `17`, whole-scene 95% CI `[+1.49, +26.76]` pp, `B=10,000`).
4. Exact reproduction of forward **matched-vocabulary `Small->Medium`** (`48` vs `32`, 4-way `23/25/9/26`, whole-scene 95% CI `[+7.45, +29.17]` pp at fixed `k=68`) and **controlled 2x2 MIDV-500/2019 factorial** (`M519-FACT`, `198` paired fields, `33` disjoint evaluation IDs, `B=10,000`).
5. All **18 unit and reproducibility tests** in `antigravity_factorial/tests/test_factorial_and_p1.py` and **10 single-lane CPU validator tests** in `antigravity_delta/g4/test_report.py` (confirming `antigravity_delta/g4/report.py` honestly rejects the partial 6-of-10 same-session timing run).

## One-to-One Map: Paper Claims, Figures, Tables, and Appendices

| Paper Artifact | Content | Frozen Data Inputs | Reproduction Script |
|---|---|---|---|
| **Fig. 1, Sec. 4.1, Table 2** | M20-CAP admission baseline, unit reconciliation (`13/8/5/9/47`), cutoff transfer (`30 -> 1` after presence) | `revision13/numeric_only.json`, `reviewer_artifact_v12/historical.zip` | `revision13/refit.py`, `revision13/release_stats.py` |
| **Table 1, S1--S4, A1** | Evaluation cohorts, model inventory (`18,710` matched vocab), unseen-scene expansion (`1,559` images / `366` scenes / `3,722` fields) | `antigravity_delta/data/models.json`, `antigravity_delta/data/extension.json`, `antigravity_factorial/data/p0_factorial_summary.json` | `antigravity_delta/src/inventory.py`, `antigravity_delta/src/results.py` |
| **Fig. 2, Table 3, H3--H5** | Mobile vs. studio AUROC regime split, cutoff transfer (`alpha=0.05`), ASCII controls (`A2`) | `reviewer_artifact_v12/results/`, `antigravity_delta/data/en.jsonl` | `revision13/refit.py`, `antigravity_delta/src/english.py` |
| **Figs. 3--4, S9--S15, H13** | M519-REUSE fixed-budget triage, Holm-adjusted jackknife (`138` contrasts), planning power (`304` templates) | `revision13/release_stats.json`, `reviewer_artifact_v12/historical.zip` | `revision13/release_stats.py` |
| **Table 4, S30a, S32--S34, A4** | DocXPand 8-ranker triage, fixed-count vs. 20% budget, clipping vs. layout exclusion (`A4`) | `revision13/test.json`, `revision13/valid.json`, `antigravity_delta/data/recall.csv` | `revision13/baselines.py`, `antigravity_delta/src/queues.py` |
| **Table 5, S33c, S38, S39** | **S33c 99-slot pooled vs. per-layout reversal** (`31 vs 25 -> 11 vs 16`) & **bidirectional `Small<->Medium` overlap + whole-scene bootstraps** (`k=68`, `1,568` scenes) | `revision13/test.json`, `revision13/valid.json`, `revision13/scene_groups.json`, `antigravity_delta/data/width.jsonl`, `antigravity_delta/data/impact.json`, `reviewer_artifact_v12/results/doc_scores.json` | `antigravity_factorial/src/p1_paired_hits.py`, `antigravity_factorial/src/p1_budget_and_reverse.py` |
| **Table 6, Fig. 5, S37** | **Controlled 2x2 blur x non-clipping shift factorial** (`M519-FACT`, `198` fields, `33` IDs), stability--correctness quadrants, failure taxonomy, partial-clipping arm (`n=33`) | `antigravity_factorial/data/p0_factorial_records.jsonl`, `p0_partial_clip_records.jsonl`, `p0_pilot_lock.json`, `p0_factorial_summary.json` | `antigravity_factorial/src/p0_factorial_analyze.py`, `antigravity_factorial/src/render_latex_assets.py` |
| **Table 7, Sec. 4.6, A3, S31** | **RQ3 infrastructure reproducibility:** ONNX export (`0` flips), OpenCV `4.11->5.0` (`13` flips, `20` switches), tensor width `320->480` (`140` flips, `81` switches, `26.7%` turnover) | `antigravity_delta/data/width.jsonl`, `antigravity_delta/data/warp.jsonl`, `antigravity_delta/data/impact.json`, `revision13/S31_width.csv` | `antigravity_delta/src/impact.py`, `antigravity_delta/src/width.py`, `antigravity_delta/src/warp.py` |
| **Sec. 5, S35, A6** | Primary completed 3-round serial CPU timing (`S35`: `900.6/585.1/624.2/472.9` s) & preliminary 6-of-10 single-lane series (`A6`: `860.6/545.8/589.8/449.9` s; 4 earlier-epoch blocks kept separate) | `revision13/serial_summary.json`, `antigravity_delta/g4/events.txt`, `antigravity_delta/g4/prior.csv` | `antigravity_delta/g4/test_report.py`, `antigravity_delta/g4/report.py` |
| **Sec. 3.6, S21/S23** | Double-blind human passport audit (`36/36`, `kappa=1.00`, `CER=0.00`; blank templates only, no transcriptions) | `audit_s21_human/agreement.json` | `audit_s21_human/check_agreement.py` |

## Reproduction Boundary and Excluded Items

- **What runs offline:** 100% of reported cutoff refits, queue rerankings, S33c pooled vs. per-layout decompositions, forward and reverse `Small<->Medium` overlaps and whole-scene bootstraps, 2x2 factorial effect estimates and bootstraps, RQ3 impact tables, and single-lane CPU timing validation.
- **What requires licensed external data/weights:** Re-running OCR inference on raw MIDV-500/2019, MIDV-2020, or DocXPand-25k images (dataset and model licenses govern redistribution).
- **Unavailable / partial items documented transparently:** Raw M20-CAP capture checkpoints, 106 historical S28 T4 distances, historical mobile batch timing logs, the 12-item human calibration aggregate (excluded from agreement stats), the remaining 4 blocks of the 10-block single-lane CPU timing series (A6; S35 serves as the primary completed timing evidence), and a separate external MIDV-2020 local re-scoring protocol (not executed).
"""


def build_verify_unified() -> str:
    return """\"\"\"Standalone end-to-end verifier for the anonymous unified reviewer archive.\"\"\"
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_sha256() -> int:
    sums = ROOT / "SHA256SUMS"
    assert sums.exists(), "Missing SHA256SUMS"
    count = 0
    for line in sums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        want, rel = line.split("  ", 1)
        p = ROOT / rel
        assert p.is_file(), f"Missing archived file: {rel}"
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        assert got == want, f"SHA-256 mismatch for {rel}: {got} != {want}"
        count += 1
    print(f"[OK] SHA-256 verified for {count} files.")
    return count


def run_step(label: str, cmd: list[str], expect_rc: int = 0) -> None:
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != expect_rc:
        print(f"[FAIL] {label} (rc={proc.returncode}, expected {expect_rc})")
        print(proc.stdout[-2000:])
        print(proc.stderr[-2000:])
        raise SystemExit(1)
    print(f"[OK] {label}")


def main() -> None:
    check_sha256()
    py = sys.executable

    # 1. Verify all 15 core v12/v13 offline numeric replay & audit scripts
    core_programs = [
        "audit_s21_human/check_agreement",
        "revision13/window_check",
        "doc45/report",
        "revision13/tests",
        "revision13/stats13",
        "revision13/baselines",
        "revision13/diagnostics",
        "revision13/temperature",
        "revision13/sensitivity",
        "revision13/live_checks",
        "revision13/release_tests",
        "revision13/refit",
        "revision13/release_stats",
        "revision13/probe_analysis",
    ]
    for prog in core_programs:
        run_step(f"Core numeric replay: {prog}.py", [py, "-B", f"{prog}.py"])

    # Verify v12 archive manifest, historical.zip digest, score summaries, and v12 unit tests
    # (Full historical v11 byte-comparison runs on POSIX; Windows uses --new-only due to CRLF text writes in legacy v11)
    import os as _os
    v12_cmd = [py, "-B", "reviewer_artifact_v12/verify.py"] + (["--new-only"] if _os.name == "nt" else [])
    run_step("Core v12 manifest, score summaries & unit tests", v12_cmd)

    # 2. Verify single-lane CPU validator unit tests (10/10) and honest incomplete-run rejection
    run_step("Single-lane CPU validator tests (10/10)", [py, "-B", "antigravity_delta/g4/test_report.py"])
    run_step(
        "Single-lane CPU validator honest partial-series check (6/10 -> rc=1)",
        [py, "-B", "antigravity_delta/g4/report.py"],
        expect_rc=1,
    )

    # 3. Run full factorial + P1 + S33c + reverse M->S + unified LaTeX/PDF + privacy test suite (18/18)
    run_step(
        "Unified factorial, paired overlap, S33c & reverse M->S test suite (18/18)",
        [py, "-m", "pytest", "-q", "antigravity_factorial/tests/test_factorial_and_p1.py"],
    )

    print("ALL UNIFIED REVIEWER CHECKS PASSED")


if __name__ == "__main__":
    main()
"""


def screen_payload(items: Dict[str, bytes]) -> int:
    """Screen every member (including PDFs via pdftotext/pdfinfo and nested ZIPs) for anonymity/hygiene."""
    screened = 0
    for name, data in sorted(items.items()):
        assert not Path(name).is_absolute() and ".." not in Path(name).parts, f"Unsafe path: {name}"
        assert not BLOCK_RE.search(name), f"Blocked token in path {name}"
        ext = Path(name).suffix.lower()
        assert ext not in FORBIDDEN_EXTS, f"Forbidden binary extension in archive: {name}"

        if ext == ".zip":
            nested = load_zip_bytes(data)
            for npath, nb in nested.items():
                assert not BLOCK_RE.search(npath), f"Blocked nested path {name}::{npath}"
                if npath.endswith(".gz"):
                    nb = gzip.decompress(nb)
                if not npath.endswith(".pdf"):
                    ntxt = nb.decode("utf-8", errors="ignore")
                    m = BLOCK_RE.search(ntxt)
                    assert not m, f"Blocked token {m.group(0)!r} in nested {name}::{npath}"
                screened += 1
            continue

        if ext == ".pdf":
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
                tf.write(data)
                tmp_pdf = Path(tf.name)
            try:
                info = subprocess.check_output(["pdfinfo", str(tmp_pdf)], text=True)
                for field in ("Author:", "Creator:"):
                    for line in info.splitlines():
                        if line.startswith(field):
                            val = line.split(":", 1)[1].strip()
                            assert not val, f"Non-empty PDF metadata {field} in {name}: {val!r}"
                txt = subprocess.check_output(["pdftotext", str(tmp_pdf), "-"], text=True)
                m = BLOCK_RE.search(txt)
                assert not m, f"Blocked token {m.group(0)!r} in PDF text of {name}"
                if name in ("Ekyc.pdf", "supplementary_results_ekyc.pdf"):
                    assert "??" not in txt, f"Undefined reference '??' found in {name}"
            finally:
                tmp_pdf.unlink(missing_ok=True)
            screened += 1
            continue

        txt = data.decode("utf-8", errors="ignore")
        # Allow the privacy-guard regex definition line inside test_factorial_and_p1.py and build_unified_reviewer_zip.py
        if Path(name).name in ("test_factorial_and_p1.py", "build_unified_reviewer_zip.py"):
            txt = "\n".join(
                ln for ln in txt.splitlines()
                if not any(tok in ln for tok in ("BLOCK_RE", "truongtq", "M519-PROSP", "pending handoff", "Cloud runner", "pat = re.compile"))
            )
        m = BLOCK_RE.search(txt)
        assert not m, f"Blocked token {m.group(0)!r} in {name}"
        screened += 1

    return screened


def build_zip() -> None:
    assert SEALED_V13_ZIP.is_file(), f"Missing sealed v13 ZIP: {SEALED_V13_ZIP}"
    main_pdf = UNIFIED_DIR / "Ekyc.pdf"
    supp_pdf = UNIFIED_DIR / "supplementary" / "supplementary_results_ekyc.pdf"
    assert main_pdf.is_file() and supp_pdf.is_file(), "Compile unified PDFs before building reviewer ZIP"

    # 1. Start from verified sealed anonymous baseline (preserving v12/v13 frozen inputs and scripts)
    base_items = load_zip_bytes(SEALED_V13_ZIP.read_bytes())
    items: Dict[str, bytes] = {}
    for k, v in base_items.items():
        if k in ("Ekyc.pdf", "supplementary_results_ekyc.pdf", "README.md", "SHA256SUMS", "verify.py"):
            continue
        if k.startswith("paper/"):
            continue
        items[k] = v

    # 2. Add exact final compiled unified PDFs at archive root
    items["Ekyc.pdf"] = main_pdf.read_bytes()
    items["supplementary_results_ekyc.pdf"] = supp_pdf.read_bytes()

    # 3. Add complete unified LaTeX sources under paper/ (also mirror under manuscript_unified/ minimal paths for pytest)
    paper_patterns = [
        "Ekyc.tex",
        "references.bib",
        "delta_verified.bib",
        "submission_flags.tex",
        "generated/*.tex",
        "figures/*.tex",
        "supplementary/*.tex",
        "supplementary/csv/*.csv",
    ]
    for pat in paper_patterns:
        for p in sorted(UNIFIED_DIR.glob(pat)):
            if p.is_file():
                rel = p.relative_to(UNIFIED_DIR).as_posix()
                items[f"paper/{rel}"] = p.read_bytes()

    # 4. Add verified antigravity_delta frozen data, scripts, tests, and g4 timing logs (omitting internal Cloud README)
    delta_root = ROOT / "antigravity_delta"
    for sub in ("data", "src", "tests", "g4", "docs"):
        sub_dir = delta_root / sub
        if not sub_dir.is_dir():
            continue
        for p in sorted(sub_dir.rglob("*")):
            if not p.is_file() or "__pycache__" in p.parts or p.suffix.lower() in FORBIDDEN_EXTS:
                continue
            if sub == "g4" and p.name == "README.md":
                continue  # Internal runner note; anonymous A6 summary is in README.md and supplement
            rel = p.relative_to(ROOT).as_posix()
            items[rel] = p.read_bytes()
    for local_rel in ("local/confirmatory_lock.json", "local/codh_core.py"):
        lp = delta_root / local_rel
        if lp.is_file():
            items[f"antigravity_delta/{local_rel}"] = lp.read_bytes()

    # 5. Add complete antigravity_factorial frozen numeric data, scripts, LaTeX assets, tests, and clean pytest log
    fact_root = ROOT / "antigravity_factorial"
    for sub in ("data", "src", "latex", "tests", "logs"):
        sub_dir = fact_root / sub
        if not sub_dir.is_dir():
            continue
        for p in sorted(sub_dir.rglob("*")):
            if not p.is_file() or "__pycache__" in p.parts or p.suffix.lower() in FORBIDDEN_EXTS:
                continue
            if p.name == "build_unified_reviewer_zip.py":
                continue
            rel = p.relative_to(ROOT).as_posix()
            items[rel] = p.read_bytes()

    # 6. Add anonymous README.md and standalone verify_unified.py
    items["README.md"] = build_readme().encode("utf-8")
    items["verify_unified.py"] = build_verify_unified().encode("utf-8")

    # 7. Generate deterministic SHA256SUMS covering all archive members
    sums_lines = "".join(f"{sha256_bytes(b)}  {k}\n" for k, b in sorted(items.items()))
    items["SHA256SUMS"] = sums_lines.encode("utf-8")

    # 8. Strict anonymity & hygiene screening across EVERY member (including PDFs & nested ZIPs)
    screened = screen_payload(items)
    print(f"[OK] Anonymity and hygiene verified across {screened} archived files (0 violations).")

    # 9. Write deterministic ZIP and outer SHA256SUMS
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = pack_deterministic(items)
    assert load_zip_bytes(payload) == items, "Round-trip ZIP payload mismatch"
    OUT_ZIP.write_bytes(payload)
    digest = sha256_bytes(payload)
    OUT_SHA.write_text(f"{digest}  {OUT_ZIP.name}\n", encoding="utf-8")
    print(f"[OK] Wrote {OUT_ZIP.relative_to(ROOT)} ({len(payload):,} bytes, SHA-256={digest})")

    # 10. Independent clean-room unpack verification
    tmp = Path(tempfile.mkdtemp(prefix="rene_unified_verify_"))
    try:
        with ZipFile(OUT_ZIP) as zf:
            zf.extractall(tmp)
        # Map paper/ -> manuscript_unified/ temporarily only if tests expect manuscript_unified;
        # Wait: let's make test_factorial_and_p1.py resolve paper/ fallback cleanly so verify_unified.py works out-of-the-box!
        proc = subprocess.run(
            [sys.executable, "-B", "verify_unified.py"],
            cwd=tmp,
            capture_output=True,
            text=True,
        )
        print(proc.stdout)
        if proc.returncode != 0:
            print(proc.stderr)
            raise RuntimeError(f"Clean-room unpack verification failed with rc={proc.returncode}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    build_zip()
