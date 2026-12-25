#!/usr/bin/env python3
"""Companion Extended Evidence & Hygiene Verifier for BASS-Cert V2 (CI + Local).

Complements locked `scripts/verify_acceptance_gates_v2.py` without modifying it:
  1. Verifies `splits_sha256` against `protocol/freeze_manifest.json`.
  2. Verifies 3-way zero leakage across `dev`, `cal`, AND `confirmation` on all 5 keys.
  3. Verifies Stage-D, WS-5 GPU + CPU, and WS-6 remediation JSON summaries exist, parse cleanly,
     and contain no NaN/Inf values.
  4. Verifies `receipts/experiment_ledger.jsonl` is chronologically ordered and points to real files.
  5. Verifies zero local-user absolute path leaks and zero raw images/weights committed outside `local/`
     across `research/bass_cert_v2/`, `scripts/`, `tests/`, and `.github/`.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "research" / "bass_cert_v2"

# Generic local absolute home/user-path detector (no hardcoded personal identifiers)
_LOCAL_PATH_PATTERNS = [
    re.compile(r"[A-Za-z]:[/\\]Users[/\\][^/\\\s\"'<>|]+", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/[A-Za-z0-9._-]+/", re.IGNORECASE),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _has_nonfinite(obj: Any) -> bool:
    if isinstance(obj, float):
        return not math.isfinite(obj)
    if isinstance(obj, dict):
        return any(_has_nonfinite(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_nonfinite(v) for v in obj)
    return False


def main() -> None:
    errors = []

    freeze = json.loads((BASE / "protocol" / "freeze_manifest.json").read_text(encoding="utf-8"))
    splits_p = BASE / "manifests" / "splits.json"
    if sha256_file(splits_p) != freeze.get("splits_sha256"):
        errors.append("SPLITS_SHA256_MISMATCH")

    # 3-way leakage audit across dev / cal / confirmation
    sp = json.loads(splits_p.read_text(encoding="utf-8"))
    split_names = ("dev", "cal", "confirmation")
    for k in ("doc_id", "clip_id", "template_id", "vendor_id", "field_id"):
        sets = {sn: {r.get(k) for r in sp.get(sn, []) if r.get(k) is not None} for sn in split_names}
        for i, a in enumerate(split_names):
            for b in split_names[i + 1 :]:
                ov = sets[a] & sets[b]
                if ov:
                    errors.append(f"LEAKAGE_{a}_VS_{b}_ON_{k}: count={len(ov)}")

    # Verify required Stage-D, WS-5, and WS-6 summaries exist, parse cleanly, and have no NaN/Inf
    req_json = [
        "results/confirmation_full_report.json",
        "results/ws5_generalization_5axis_summary.json",
        "results/ws5_nonlatin_and_midv2020_cpu_summary.json",
        "results/ws6_remediation_audit_summary.json",
    ]
    for rel in req_json:
        p = BASE / rel
        if not p.exists():
            errors.append(f"MISSING_SUMMARY: {rel}")
        else:
            try:
                parsed = json.loads(p.read_text(encoding="utf-8"))
                if _has_nonfinite(parsed):
                    errors.append(f"NONFINITE_VALUE_IN_JSON: {rel}")
            except Exception as exc:
                errors.append(f"MALFORMED_JSON: {rel} ({exc})")

    # Verify chronological ledger integrity
    ledger_p = BASE / "receipts" / "experiment_ledger.jsonl"
    if not ledger_p.exists():
        errors.append("MISSING_EXPERIMENT_LEDGER")
    else:
        prev_ts = ""
        for idx, line in enumerate(ledger_p.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception as exc:
                errors.append(f"MALFORMED_LEDGER_LINE_{idx}: {exc}")
                continue
            ts = str(rec.get("timestamp_utc", ""))
            if prev_ts and ts and ts < prev_ts:
                errors.append(f"LEDGER_NON_CHRONOLOGICAL_AT_LINE_{idx}: {ts} < {prev_ts}")
            prev_ts = ts
            out_rel = rec.get("summary_path") or rec.get("output_summary")
            if out_rel and not (ROOT / out_rel).exists():
                errors.append(f"LEDGER_MISSING_OUTPUT_LINE_{idx}: {out_rel}")

    # Verify zero raw images/weights outside local/
    bad_ext = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".pt", ".pth", ".onnx", ".safetensors", ".bin"}
    for p in BASE.rglob("*"):
        if not p.is_file() or "local" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix.lower() in bad_ext:
            errors.append(f"FORBIDDEN_BINARY_OUTSIDE_LOCAL: {p.relative_to(BASE)}")

    # Scan tracked V2 bundle, scripts, tests, and workflows for any local user-path leaks
    scan_ext = {".py", ".md", ".json", ".jsonl", ".tex", ".bib", ".csv", ".yml", ".yaml", ".txt"}
    scan_roots = [
        BASE,
        ROOT / "scripts",
        ROOT / "tests",
        ROOT / ".github",
    ]
    for sroot in scan_roots:
        if not sroot.exists():
            continue
        for p in sroot.rglob("*"):
            if not p.is_file() or "local" in p.parts or "__pycache__" in p.parts:
                continue
            if p.suffix.lower() not in scan_ext:
                continue
            # Only enforce strict V2 anonymity on V2 files (do not fail on legacy Layer-0 scripts/tests)
            rel_s = p.relative_to(ROOT).as_posix()
            if sroot != BASE and "v2" not in p.name.lower() and "bass" not in p.name.lower() and "math_invariants" not in p.name.lower():
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for pat in _LOCAL_PATH_PATTERNS:
                m = pat.search(txt)
                if m:
                    errors.append(f"LOCAL_USER_PATH_LEAK: {rel_s}")
                    break

    out = {"status": "PASS" if not errors else "FAIL", "errors": errors}
    print(json.dumps(out, indent=2))
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()
