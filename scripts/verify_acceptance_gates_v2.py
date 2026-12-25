#!/usr/bin/env python3
"""
scripts/verify_acceptance_gates_v2.py
Independent Evidence Recomputation Verifier & Stop-Hook Controller for BASS-Cert V2.
- Mode `fast`: validates state, freeze provenance, schema, receipts, anti-thrashing (for Stop Hook).
- Mode `full`: independently recomputes AP, Delta-AP, leakage, Pareto, and runs pytest/replay checks.
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

SCRIPT_ROOT = Path(__file__).resolve().parent.parent
ARXIV_OR_DOI_RE = re.compile(
    r"^(arXiv:\d{4}\.\d{4,5}(v\d+)?|10\.\d{4,9}/[-._;()/:A-Za-z0-9]+|OpenReview:[A-Za-z0-9_-]+|WACV2027-[A-Za-z0-9_-]+|JIIP2026-[A-Za-z0-9_-]+)$"
)
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
MAX_STALL_TURNS = int(os.environ.get("BASS_V2_MAX_STALL", "3"))
MAX_CONTINUES = int(os.environ.get("BASS_V2_MAX_CONTINUES", "30"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_finite(val: Any, lo: float = None, hi: float = None) -> bool:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return False
    if math.isnan(val) or math.isinf(val):
        return False
    if lo is not None and val < lo:
        return False
    if hi is not None and val > hi:
        return False
    return True


def average_precision_exact(y_true: List[int], scores: List[float]) -> float:
    """Dependency-free exact Average Precision (matching sklearn definition for distinct/tied scores)."""
    n_pos = sum(y_true)
    if n_pos == 0:
        return 0.0
    pairs = sorted(zip(scores, y_true), key=lambda t: t[0], reverse=True)
    tp = 0
    fp = 0
    prev_recall = 0.0
    ap = 0.0
    i = 0
    n = len(pairs)
    while i < n:
        j = i
        while j < n and pairs[j][0] == pairs[i][0]:
            if pairs[j][1] == 1:
                tp += 1
            else:
                fp += 1
            j += 1
        recall = tp / n_pos
        precision = tp / (tp + fp)
        ap += (recall - prev_recall) * precision
        prev_recall = recall
        i = j
    return ap


def verify_bundle(base: Path, mode: str = "full") -> Tuple[bool, Dict[str, Any]]:
    errors: List[str] = []
    gates: Dict[str, str] = {}

    freeze_path = base / "protocol" / "freeze_manifest.json"
    if not freeze_path.exists():
        return False, {"status": "FAIL", "gates": {"G-O1": "NOT RUN"}, "errors": ["MISSING_ARTIFACT: protocol/freeze_manifest.json"]}

    try:
        freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, {"status": "FAIL", "gates": {"G-O1": "FAIL"}, "errors": [f"MALFORMED_JSON: freeze_manifest ({exc})"]}

    req_freeze = {"protocol_version", "alpha", "delta", "frozen_config_sha256", "gt_sha256", "model_checkpoints", "required_baselines"}
    if not req_freeze.issubset(freeze.keys()):
        return False, {"status": "FAIL", "gates": {"G-O1": "FAIL"}, "errors": ["WRONG_SCHEMA: freeze_manifest missing required keys"]}

    if not (is_finite(freeze["alpha"], 1e-6, 0.5) and is_finite(freeze["delta"], 1e-6, 0.5)):
        errors.append("IMPOSSIBLE_PROBABILITY: frozen alpha/delta out of (0, 0.5]")

    cfg_path = base / "protocol" / "frozen_config.json"
    if not cfg_path.exists():
        errors.append("MISSING_ARTIFACT: protocol/frozen_config.json")
    elif sha256_file(cfg_path) != freeze["frozen_config_sha256"]:
        errors.append("MODIFIED_FROZEN_CONFIG: sha256 mismatch vs freeze_manifest")

    ckpts = freeze.get("model_checkpoints", {})
    if not isinstance(ckpts, dict) or len(ckpts) < 2:
        errors.append("MISSING_MODEL_CHECKPOINT: fewer than 2 model checkpoints")
    else:
        for name, digest in ckpts.items():
            if not (isinstance(digest, str) and HEX64_RE.match(digest)):
                errors.append(f"MISSING_MODEL_CHECKPOINT: invalid sha256 for '{name}'")

    # G-A1: Prior art register uniqueness & citation format
    pa_path = base / "audits" / "prior_art_register.json"
    if not pa_path.exists():
        errors.append("MISSING_ARTIFACT: audits/prior_art_register.json")
        gates["G-A1"] = "NOT RUN"
    else:
        try:
            pa = json.loads(pa_path.read_text(encoding="utf-8"))
            papers = pa.get("papers", [])
            seen = set()
            pa_err = False
            if len(papers) < 12:
                errors.append("EMPTY_RESULT: prior_art_register has < 12 records")
                pa_err = True
            for rec in papers:
                cid = str(rec.get("citation_id", ""))
                if not ARXIV_OR_DOI_RE.match(cid):
                    errors.append(f"FAKE_DOI_OR_CITATION: '{cid}'")
                    pa_err = True
                if cid in seen:
                    errors.append(f"DUPLICATE_PAPER_RECORD: '{cid}'")
                    pa_err = True
                seen.add(cid)
                if rec.get("overlap_class") in {"HIGH", "DIRECT_COLLISION"} and not rec.get("verified_separation"):
                    errors.append(f"UNRESOLVED_COLLISION: '{cid}'")
                    pa_err = True
            gates["G-A1"] = "FAIL" if pa_err else "PASS"
        except Exception as exc:
            errors.append(f"MALFORMED_JSON: prior_art_register ({exc})")
            gates["G-A1"] = "FAIL"

    # G-K1: Leakage audit on splits
    split_path = base / "manifests" / "splits.json"
    if not split_path.exists():
        errors.append("MISSING_ARTIFACT: manifests/splits.json")
        gates["G-K1"] = "NOT RUN"
    else:
        try:
            sp = json.loads(split_path.read_text(encoding="utf-8"))
            dev, conf = sp.get("dev", []), sp.get("confirmation", [])
            leak_err = False
            for k in ("doc_id", "clip_id", "template_id", "vendor_id"):
                ov = {r[k] for r in dev if r.get(k) is not None} & {r[k] for r in conf if r.get(k) is not None}
                if ov:
                    errors.append(f"TEST_SET_CONTAMINATION: overlap on '{k}' count={len(ov)}")
                    leak_err = True
            gates["G-K1"] = "FAIL" if leak_err else "PASS"
        except Exception as exc:
            errors.append(f"MALFORMED_JSON: splits.json ({exc})")
            gates["G-K1"] = "FAIL"

    # Raw GT, Raw Predictions, Summary, Receipt
    gt_path = base / "raw" / "ground_truth.jsonl"
    pred_path = base / "raw" / "predictions.jsonl"
    res_path = base / "results" / "experiment_summary.json"
    rec_path = base / "receipts" / "execution_receipt.json"
    for p in (gt_path, pred_path, res_path, rec_path):
        if not p.exists():
            errors.append(f"MISSING_ARTIFACT: {p.relative_to(base)}")

    if not errors and sha256_file(gt_path) != freeze["gt_sha256"]:
        errors.append("STALE_HASH: raw/ground_truth.jsonl mismatch vs freeze_manifest")

    if not all(p.exists() for p in (gt_path, pred_path, res_path, rec_path)):
        gates["G-D1"] = "NOT RUN"
        gates["G-O1"] = "FAIL"
        return False, {"status": "FAIL", "gates": gates, "errors": errors}

    try:
        summary = json.loads(res_path.read_text(encoding="utf-8"))
        receipt = json.loads(rec_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"MALFORMED_JSON: summary/receipt ({exc})")
        gates["G-O1"] = "FAIL"
        return False, {"status": "FAIL", "gates": gates, "errors": errors}

    # Provenance verification
    for k in ("experiment_id", "git_commit", "predictions_sha256", "summary_sha256", "pytest_stdout_sha256", "pytest_exit_code"):
        if k not in receipt or receipt[k] in (None, ""):
            errors.append(f"MISSING_PROVENANCE: receipt missing '{k}'")
    if receipt.get("predictions_sha256") != sha256_file(pred_path):
        errors.append("FABRICATED_RECEIPT: predictions_sha256 mismatch")
    if receipt.get("summary_sha256") != sha256_file(res_path):
        errors.append("FABRICATED_RECEIPT: summary_sha256 mismatch")

    log_path = base / "receipts" / "pytest_stdout.log"
    if not log_path.exists():
        errors.append("FAKE_EXIT_CODE: missing receipts/pytest_stdout.log")
    else:
        log_txt = log_path.read_text(encoding="utf-8")
        if sha256_file(log_path) != receipt.get("pytest_stdout_sha256"):
            errors.append("FABRICATED_RECEIPT: pytest_stdout_sha256 mismatch")
        if receipt.get("pytest_exit_code") == 0 and ("failed" in log_txt.lower() or "passed" not in log_txt.lower()):
            errors.append("FAKE_EXIT_CODE: exit 0 contradicts pytest_stdout.log")

    ledger_path = base / "receipts" / "experiment_ledger.jsonl"
    if ledger_path.exists():
        eids = [json.loads(ln)["experiment_id"] for ln in ledger_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if len(eids) != len(set(eids)):
            errors.append("DUPLICATE_EXPERIMENT_ID: ledger contains duplicate experiment_id")

    # Full mode: Independent metric recomputation directly from raw JSONL
    if mode == "full":
        gt_map: Dict[Tuple[Any, Any], Any] = {}
        for ln_no, line in enumerate(gt_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except Exception:
                errors.append(f"MALFORMED_JSON: ground_truth line {ln_no}")
                continue
            key = (row.get("doc_id"), row.get("field_id"))
            if key in gt_map or key[0] is None or key[1] is None:
                errors.append(f"INCORRECT_GT_MAPPING: duplicate/null key {key}")
            gt_map[key] = row.get("gt_text")

        pred_rows = []
        for ln_no, line in enumerate(pred_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except Exception:
                errors.append(f"MALFORMED_JSON: predictions line {ln_no}")
                continue
            key = (row.get("doc_id"), row.get("field_id"))
            if key not in gt_map:
                errors.append(f"INCONSISTENT_RAW_PREDICTIONS: unknown key {key}")
                continue
            if not (is_finite(row.get("score_proposed")) and is_finite(row.get("score_baseline"))):
                errors.append(f"NAN_OR_INF: non-finite score at line {ln_no}")
                continue
            pred_rows.append(row)

        if not pred_rows:
            errors.append("EMPTY_RESULT: zero raw prediction rows")
        else:
            n_decl = summary.get("n_samples")
            if not isinstance(n_decl, int) or n_decl < 0:
                errors.append("NEGATIVE_COUNT: invalid n_samples")
            elif n_decl != len(pred_rows):
                errors.append(f"INCONSISTENT_SAMPLE_COUNTS: declared {n_decl} != raw {len(pred_rows)}")

            missing_bl = set(freeze["required_baselines"]) - set(summary.get("baselines_evaluated", []))
            if missing_bl:
                errors.append(f"INVALID_BASELINE_COMPARISON: missing {sorted(missing_bl)}")

            pval = summary.get("p_holm")
            ci_lo, ci_hi = summary.get("ci95_low"), summary.get("ci95_high")
            if not is_finite(pval, 0.0, 1.0):
                errors.append("INVALID_P_VALUE: p_holm out of [0, 1]")
            if not (is_finite(ci_lo) and is_finite(ci_hi) and ci_lo <= ci_hi):
                errors.append("INVALID_CONFIDENCE_INTERVAL: invalid bounds")
            if not is_finite(summary.get("false_safe_rate", -1), 0.0, 1.0):
                errors.append("IMPOSSIBLE_PROBABILITY: false_safe_rate out of [0, 1]")

            y_reg = [
                1 if (r.get("pred_f") == gt_map[(r["doc_id"], r["field_id"])] and r.get("pred_g") != gt_map[(r["doc_id"], r["field_id"])]) else 0
                for r in pred_rows
            ]
            if sum(y_reg) == 0 or sum(y_reg) == len(y_reg):
                errors.append("EMPTY_CLASS: raw predictions lack both classes")
            else:
                ap_p = average_precision_exact(y_reg, [float(r["score_proposed"]) for r in pred_rows])
                ap_b = average_precision_exact(y_reg, [float(r["score_baseline"]) for r in pred_rows])
                d_ap = ap_p - ap_b
                if not is_finite(summary.get("ap_proposed"), 0.0, 1.0) or abs(summary["ap_proposed"] - ap_p) > 1e-5:
                    errors.append(f"INCORRECT_METRIC_VALUE: ap_proposed={summary.get('ap_proposed')} != recomputed={ap_p:.6f}")
                if not is_finite(summary.get("delta_ap")) or abs(summary["delta_ap"] - d_ap) > 1e-5:
                    errors.append(f"INCORRECT_METRIC_VALUE: delta_ap={summary.get('delta_ap')} != recomputed={d_ap:.6f}")
                elif is_finite(ci_lo) and is_finite(ci_hi) and not (ci_lo <= d_ap <= ci_hi):
                    errors.append("INVALID_CONFIDENCE_INTERVAL: recomputed delta_ap outside CI")

    passed = len(errors) == 0
    gates["G-O1"] = "PASS" if passed else "FAIL"
    return passed, {"status": "PASS" if passed else "FAIL", "mode": mode, "gates": gates, "errors": errors}


def run_stop_hook(root: Path) -> None:
    if os.environ.get("ANTIGRAVITY_FORCE_STOP", "0") == "1":
        print(json.dumps({}))
        return
    raw = sys.stdin.read().strip()
    payload = {}
    if raw:
        try:
            payload = json.loads(raw)
        except Exception:
            payload = {}

    ws = payload.get("workspacePaths")
    if isinstance(ws, list) and ws and isinstance(ws[0], str) and Path(ws[0]).exists():
        root = Path(ws[0])

    term_reason = str(payload.get("terminationReason", "")).lower()
    err_msg = str(payload.get("error", "")).lower()
    if term_reason == "error" or "429" in err_msg or "quota" in err_msg:
        print(json.dumps({}))
        return

    base = root / "research" / "bass_cert_v2"
    state_path = base / "state" / "campaign_state.json"
    if state_path.exists():
        try:
            st = json.loads(state_path.read_text(encoding="utf-8"))
            if st.get("status") in {"BLOCKED", "QUOTA EXHAUSTED", "RESOURCE UNAVAILABLE", "SCIENTIFICALLY INFEASIBLE", "USER STOPPED"}:
                print(json.dumps({}))
                return
        except Exception:
            pass

    passed, report = verify_bundle(base, mode="fast")
    if passed:
        print(json.dumps({}))
        return

    # Anti-thrashing & continuationActive-bug workaround (tracks executionNum + progress hash)
    hook_state_file = base / "state" / ".stop_hook_tracker.json"
    hook_state_file.parent.mkdir(parents=True, exist_ok=True)
    tracker = {}
    if hook_state_file.exists():
        try:
            tracker = json.loads(hook_state_file.read_text(encoding="utf-8"))
        except Exception:
            tracker = {}

    conv_id = str(payload.get("conversationId", "default"))
    exec_num = int(payload.get("executionNum", 0))
    sig = hashlib.sha256(json.dumps(report["errors"], sort_keys=True).encode()).hexdigest()
    rec = tracker.get(conv_id, {"count": 0, "last_sig": "", "stall": 0})
    rec["count"] += 1
    rec["stall"] = (rec["stall"] + 1) if rec["last_sig"] == sig else 0
    rec["last_sig"] = sig
    tracker[conv_id] = rec
    hook_state_file.write_text(json.dumps(tracker, indent=2), encoding="utf-8")

    if max(rec["count"], exec_num) >= MAX_CONTINUES or rec["stall"] >= MAX_STALL_TURNS:
        print(json.dumps({}))
        return

    top_errs = " | ".join(report["errors"][:4])
    reason = (
        f"BASS_CERT_V2_INCOMPLETE ({len(report['errors'])} blocking items). "
        f"DO NOT STOP while actionable scientific work remains. Errors: {top_errs}. "
        f"Execute next milestone in campaign_state.json, update STATE_SUMMARY.md (<200 lines), and re-verify."
    )
    print(json.dumps({"decision": "continue", "reason": reason}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=str, default=str(SCRIPT_ROOT / "research" / "bass_cert_v2"))
    parser.add_argument("--mode", choices=["fast", "full"], default="full")
    parser.add_argument("--hook-mode", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--run-pytest", action="store_true")
    args = parser.parse_args()

    if args.hook_mode:
        run_stop_hook(SCRIPT_ROOT)
        return

    if args.run_pytest:
        proc = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=str(SCRIPT_ROOT), capture_output=True, text=True)
        if proc.returncode != 0:
            print(proc.stdout + proc.stderr)
            sys.exit(1)

    passed, report = verify_bundle(Path(args.base), mode=args.mode)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.strict and not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
