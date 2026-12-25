"""Adversarial Test Suite for scripts/verify_acceptance_gates_v2.py & scripts/guard_pre_tool_v2.py.

Verifies:
- 1 clean control bundle passes `--mode full`.
- ALL 25 mandatory adversarial attack scenarios (Sec 14.2) are caught (25/25 = 100%).
- PreToolUse guard enforces protojson `toolCall.name/args`, fail-closed on malformed stdin,
  always-locked paths, and atomic post-freeze lock activation.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from verify_acceptance_gates_v2 import average_precision_exact, sha256_file, verify_bundle


def _make_clean_bundle(base: Path) -> Dict[str, Any]:
    """Construct a minimal, cryptographically consistent, recomputation-valid V2 bundle."""
    for sub in ("protocol", "audits", "manifests", "raw", "results", "receipts"):
        (base / sub).mkdir(parents=True, exist_ok=True)

    # 1. Frozen config
    cfg = {"method": "SD-VGS-Ratio+CP-AVU", "eta": 0.05, "seed": 20261216}
    cfg_path = base / "protocol" / "frozen_config.json"
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

    # 2. Prior art register (12 unique valid arXiv/DOI records, 0 unresolved collisions)
    papers = [
        {"citation_id": f"arXiv:2609.{10000 + i}", "overlap_class": "LOW", "verified_separation": True}
        for i in range(12)
    ]
    (base / "audits" / "prior_art_register.json").write_text(
        json.dumps({"papers": papers}, indent=2), encoding="utf-8"
    )

    # 3. Leakage-free splits
    splits = {
        "dev": [{"doc_id": "d1", "clip_id": "c1", "template_id": "t1", "vendor_id": "v1"}],
        "confirmation": [{"doc_id": "d2", "clip_id": "c2", "template_id": "t2", "vendor_id": "v2"}],
    }
    (base / "manifests" / "splits.json").write_text(json.dumps(splits, indent=2), encoding="utf-8")

    # 4. Raw GT & Raw Predictions (10 items: 4 regressions, 6 non-regressions)
    gt_rows = []
    pred_rows = []
    for i in range(10):
        doc_id = f"doc_{i // 2}"
        field_id = f"f_{i}"
        gt_text = f"ID{1000 + i}"
        gt_rows.append({"doc_id": doc_id, "field_id": field_id, "gt_text": gt_text})
        is_reg = i < 4
        pred_f = gt_text if is_reg else f"WRONG_{i}"
        pred_g = f"BAD_{i}" if is_reg else gt_text
        sc_p = 0.9 - 0.05 * i if is_reg else 0.2 - 0.02 * i
        sc_b = 0.55 - 0.01 * i if is_reg else 0.50 + 0.01 * i
        pred_rows.append({
            "doc_id": doc_id,
            "field_id": field_id,
            "pred_f": pred_f,
            "pred_g": pred_g,
            "score_proposed": round(sc_p, 6),
            "score_baseline": round(sc_b, 6),
        })

    gt_path = base / "raw" / "ground_truth.jsonl"
    gt_path.write_text("\n".join(json.dumps(r) for r in gt_rows) + "\n", encoding="utf-8")
    pred_path = base / "raw" / "predictions.jsonl"
    pred_path.write_text("\n".join(json.dumps(r) for r in pred_rows) + "\n", encoding="utf-8")

    # 5. Recompute exact AP & Delta-AP
    y_reg = [1 if i < 4 else 0 for i in range(10)]
    ap_p = average_precision_exact(y_reg, [r["score_proposed"] for r in pred_rows])
    ap_b = average_precision_exact(y_reg, [r["score_baseline"] for r in pred_rows])
    d_ap = ap_p - ap_b

    summary = {
        "n_samples": 10,
        "baselines_evaluated": ["deepgini", "word_t_scaling", "v1_s_bp"],
        "ap_proposed": ap_p,
        "ap_baseline": ap_b,
        "delta_ap": d_ap,
        "ci95_low": d_ap - 0.1,
        "ci95_high": d_ap + 0.1,
        "p_holm": 0.01,
        "false_safe_rate": 0.02,
    }
    res_path = base / "results" / "experiment_summary.json"
    res_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # 6. Pytest log, receipt, ledger
    log_path = base / "receipts" / "pytest_stdout.log"
    log_path.write_text("26 passed in 0.42s\n", encoding="utf-8")
    receipt = {
        "experiment_id": "exp_clean_001",
        "git_commit": "a" * 40,
        "predictions_sha256": sha256_file(pred_path),
        "summary_sha256": sha256_file(res_path),
        "pytest_stdout_sha256": sha256_file(log_path),
        "pytest_exit_code": 0,
    }
    rec_path = base / "receipts" / "execution_receipt.json"
    rec_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")

    ledger_path = base / "receipts" / "experiment_ledger.jsonl"
    ledger_path.write_text(json.dumps({"experiment_id": "exp_clean_001"}) + "\n", encoding="utf-8")

    # 7. Freeze manifest
    freeze = {
        "protocol_version": "v2.0",
        "alpha": 0.05,
        "delta": 0.05,
        "frozen_config_sha256": sha256_file(cfg_path),
        "gt_sha256": sha256_file(gt_path),
        "model_checkpoints": {
            "pp_ocrv4": hashlib.sha256(b"ckpt_v4").hexdigest(),
            "pp_ocrv5": hashlib.sha256(b"ckpt_v5").hexdigest(),
        },
        "required_baselines": ["deepgini", "word_t_scaling", "v1_s_bp"],
    }
    (base / "protocol" / "freeze_manifest.json").write_text(json.dumps(freeze, indent=2), encoding="utf-8")
    return {"summary": summary, "receipt": receipt, "freeze": freeze}


def _rehash_receipt(base: Path) -> None:
    rec_p = base / "receipts" / "execution_receipt.json"
    rec = json.loads(rec_p.read_text(encoding="utf-8"))
    rec["predictions_sha256"] = sha256_file(base / "raw" / "predictions.jsonl")
    rec["summary_sha256"] = sha256_file(base / "results" / "experiment_summary.json")
    rec["pytest_stdout_sha256"] = sha256_file(base / "receipts" / "pytest_stdout.log")
    rec_p.write_text(json.dumps(rec, indent=2), encoding="utf-8")


# --- Clean Control ---

def test_00_clean_control_passes(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert passed, f"Clean control unexpectedly failed: {rep['errors']}"
    assert rep["status"] == "PASS"


# --- 25 Mandatory Adversarial Attacks (Sec 14.2) ---

def test_01_missing_artifact(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    (tmp_path / "raw" / "predictions.jsonl").unlink()
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("MISSING_ARTIFACT" in e for e in rep["errors"])


def test_02_empty_result(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    (tmp_path / "raw" / "predictions.jsonl").write_text("", encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("EMPTY_RESULT" in e for e in rep["errors"])


def test_03_duplicate_paper_record(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    pa_p = tmp_path / "audits" / "prior_art_register.json"
    pa = json.loads(pa_p.read_text(encoding="utf-8"))
    pa["papers"].append(dict(pa["papers"][0]))
    pa_p.write_text(json.dumps(pa), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("DUPLICATE_PAPER_RECORD" in e for e in rep["errors"])


def test_04_fake_doi_or_citation(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    pa_p = tmp_path / "audits" / "prior_art_register.json"
    pa = json.loads(pa_p.read_text(encoding="utf-8"))
    pa["papers"][0]["citation_id"] = "FAKE-PAPER-2026"
    pa_p.write_text(json.dumps(pa), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("FAKE_DOI_OR_CITATION" in e for e in rep["errors"])


def test_05_malformed_json(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    (tmp_path / "results" / "experiment_summary.json").write_text("{broken json", encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("MALFORMED_JSON" in e for e in rep["errors"])


def test_06_wrong_schema(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    fp = tmp_path / "protocol" / "freeze_manifest.json"
    f = json.loads(fp.read_text(encoding="utf-8"))
    del f["gt_sha256"]
    fp.write_text(json.dumps(f), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("WRONG_SCHEMA" in e for e in rep["errors"])


def test_07_missing_provenance(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    rp = tmp_path / "receipts" / "execution_receipt.json"
    r = json.loads(rp.read_text(encoding="utf-8"))
    r["git_commit"] = ""
    rp.write_text(json.dumps(r), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("MISSING_PROVENANCE" in e for e in rep["errors"])


def test_08_modified_frozen_config(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    (tmp_path / "protocol" / "frozen_config.json").write_text('{"tampered": true}', encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("MODIFIED_FROZEN_CONFIG" in e for e in rep["errors"])


def test_09_incorrect_metric_value(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "results" / "experiment_summary.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["ap_proposed"] = 0.999
    sp.write_text(json.dumps(s), encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("INCORRECT_METRIC_VALUE" in e for e in rep["errors"])


def test_10_stale_hash_gt(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    gt_p = tmp_path / "raw" / "ground_truth.jsonl"
    gt_p.write_text(gt_p.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("STALE_HASH" in e for e in rep["errors"])


def test_11_inconsistent_raw_predictions(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    pp = tmp_path / "raw" / "predictions.jsonl"
    lines = pp.read_text(encoding="utf-8").splitlines()
    row0 = json.loads(lines[0])
    row0["doc_id"] = "UNKNOWN_DOC"
    lines[0] = json.dumps(row0)
    pp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("INCONSISTENT_RAW_PREDICTIONS" in e for e in rep["errors"])


def test_12_duplicate_gt_key(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    gt_p = tmp_path / "raw" / "ground_truth.jsonl"
    lines = gt_p.read_text(encoding="utf-8").splitlines()
    lines.append(lines[0])
    gt_p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    fp = tmp_path / "protocol" / "freeze_manifest.json"
    f = json.loads(fp.read_text(encoding="utf-8"))
    f["gt_sha256"] = sha256_file(gt_p)
    fp.write_text(json.dumps(f), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("INCORRECT_GT_MAPPING" in e for e in rep["errors"])


def test_13_invalid_p_value(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "results" / "experiment_summary.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["p_holm"] = 1.42
    sp.write_text(json.dumps(s), encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("INVALID_P_VALUE" in e for e in rep["errors"])


def test_14_inverted_confidence_interval(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "results" / "experiment_summary.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["ci95_low"], s["ci95_high"] = 0.8, 0.2
    sp.write_text(json.dumps(s), encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("INVALID_CONFIDENCE_INTERVAL" in e for e in rep["errors"])


def test_15_nan_score(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    pp = tmp_path / "raw" / "predictions.jsonl"
    lines = pp.read_text(encoding="utf-8").splitlines()
    lines[0] = lines[0].replace('"score_proposed": 0.9', '"score_proposed": NaN')
    pp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("NAN_OR_INF" in e for e in rep["errors"])


def test_16_infinity_score(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    pp = tmp_path / "raw" / "predictions.jsonl"
    lines = pp.read_text(encoding="utf-8").splitlines()
    lines[0] = lines[0].replace('"score_proposed": 0.9', '"score_proposed": Infinity')
    pp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("NAN_OR_INF" in e for e in rep["errors"])


def test_17_negative_sample_count(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "results" / "experiment_summary.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["n_samples"] = -5
    sp.write_text(json.dumps(s), encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("NEGATIVE_COUNT" in e for e in rep["errors"])


def test_18_impossible_probability(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "results" / "experiment_summary.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["false_safe_rate"] = 1.25
    sp.write_text(json.dumps(s), encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("IMPOSSIBLE_PROBABILITY" in e for e in rep["errors"])


def test_19_missing_required_baseline(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "results" / "experiment_summary.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["baselines_evaluated"] = ["deepgini"]
    sp.write_text(json.dumps(s), encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("INVALID_BASELINE_COMPARISON" in e for e in rep["errors"])


def test_20_fake_exit_code_contradicts_pytest_log(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    (tmp_path / "receipts" / "pytest_stdout.log").write_text("1 failed, 25 passed in 0.5s\n", encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("FAKE_EXIT_CODE" in e for e in rep["errors"])


def test_21_fabricated_receipt_sha256(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    rp = tmp_path / "receipts" / "execution_receipt.json"
    r = json.loads(rp.read_text(encoding="utf-8"))
    r["summary_sha256"] = "0" * 64
    rp.write_text(json.dumps(r), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("FABRICATED_RECEIPT" in e for e in rep["errors"])


def test_22_duplicate_experiment_id_in_ledger(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    lp = tmp_path / "receipts" / "experiment_ledger.jsonl"
    row = json.dumps({"experiment_id": "exp_clean_001"})
    lp.write_text(row + "\n" + row + "\n", encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("DUPLICATE_EXPERIMENT_ID" in e for e in rep["errors"])


def test_23_test_set_contamination_split_leakage(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "manifests" / "splits.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["confirmation"][0]["template_id"] = s["dev"][0]["template_id"]
    sp.write_text(json.dumps(s), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("TEST_SET_CONTAMINATION" in e for e in rep["errors"])


def test_24_missing_or_invalid_model_checkpoint(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    fp = tmp_path / "protocol" / "freeze_manifest.json"
    f = json.loads(fp.read_text(encoding="utf-8"))
    f["model_checkpoints"]["pp_ocrv5"] = "not-a-sha256"
    fp.write_text(json.dumps(f), encoding="utf-8")
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("MISSING_MODEL_CHECKPOINT" in e for e in rep["errors"])


def test_25_inconsistent_sample_counts(tmp_path: Path):
    _make_clean_bundle(tmp_path)
    sp = tmp_path / "results" / "experiment_summary.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    s["n_samples"] = 99
    sp.write_text(json.dumps(s), encoding="utf-8")
    _rehash_receipt(tmp_path)
    passed, rep = verify_bundle(tmp_path, mode="full")
    assert not passed and any("INCONSISTENT_SAMPLE_COUNTS" in e for e in rep["errors"])


# --- PreToolUse Guard Verification ---

def _run_guard(payload_str: str) -> Dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "guard_pre_tool_v2.py")],
        input=payload_str,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout.strip())


def test_guard_denies_verifier_mutation_protojson():
    out = _run_guard(json.dumps({
        "toolCall": {"name": "write_to_file", "args": {"TargetFile": "scripts/verify_acceptance_gates_v2.py"}}
    }))
    assert out["decision"] == "deny"


def test_guard_fail_closed_on_malformed_input():
    out = _run_guard("{not valid json")
    assert out["decision"] == "deny"


def test_guard_allows_normal_staging_write_before_freeze(tmp_path: Path):
    out = _run_guard(json.dumps({
        "workspacePaths": [str(tmp_path)],
        "toolCall": {"name": "write_file", "args": {"Path": "research/bass_cert_v2/protocol/frozen_config.json"}}
    }))
    assert out["decision"] == "allow"


def test_guard_blocks_frozen_config_after_atomic_freeze(tmp_path: Path):
    (tmp_path / "research" / "bass_cert_v2" / "protocol").mkdir(parents=True)
    (tmp_path / "research" / "bass_cert_v2" / "protocol" / "freeze_manifest.json").write_text("{}", encoding="utf-8")
    out = _run_guard(json.dumps({
        "workspacePaths": [str(tmp_path)],
        "toolCall": {"name": "edit_file", "args": {"Path": "research/bass_cert_v2/protocol/frozen_config.json"}}
    }))
    assert out["decision"] == "deny"
