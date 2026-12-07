"""G13.10-D independent development panel execution and scoring.

Executes real FastViT-SA24 + RapidOCR latin_PP-OCRv5 + QualityAssessment + TD3 MRZ
on the frozen 30-ID (60-capture) unexposed development panel with resumable
per-capture checkpoints. Evaluates original, combined_strict, combined_domain,
and GT-quad oracle (under author_rectify) on the exact same captures.
Emits only authorized aggregate metrics; zero raw identity values.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import cv2
import numpy as np
import torch

from ekyc.config import Settings
from ekyc.module1_quality import QualityAssessment
from research.recovery_runtime import RecoveryEngine, make_view
from .field_adapter import adapt_predictions
from .oracle_order import author_rectify
from .pilot import DATE_FORMAT, canonical_date, prediction, refs, schema
from .pilot_analysis import analyze, compare, matched_gate_budget
from .run_modular import LOCK, MRZ, READER, mrz_gate, write_once
from .score import judge

DEV_ROOT = Path("research/evidence_contract/local/g13/dev_panel")
MANIFEST = DEV_ROOT / "dev_captures.jsonl"
MODULE = Path(__file__).parent

FROZEN_HASHES = {
    "field_adapter.py": "5b7f5293e14f9cfd582aa220ca14953282601e09e47f59225e82ef490eace7c6",
    "pilot.py": "ae0f6793d3da60a29f3c7115114574d4c4c95e26ce723b5745ca19d8cdf37ba4",
    "score.py": "1cd590342fc701b8cbbd2b8c74f8d2063ebd8b7ef8bd2fd64be7f317b956808c",
    "pilot_analysis.py": "30b88a6659727fe7fc9d72bbf9fd80ae14366ad64c1de2d6b3eae40128cbb705",
}


def digest(p):
    with Path(p).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_frozen_protocol():
    for name, expected in FROZEN_HASHES.items():
        actual = digest(MODULE / name)
        if actual != expected:
            raise ValueError(f"Frozen protocol violation: {name} sha256 {actual} != {expected}")


def observe_ocr_and_gates(engine, img, rec, quality, kind, threshold):
    start = time.perf_counter()
    if kind == "predicted":
        location = engine.locate(img)
        pixels, _, mode, _ = make_view(img, location, "completion")
    else:
        pixels, _ = author_rectify(img, np.float32(rec["quad"]))
        mode = "gt_quad_author"
    tokens = engine.ocr(pixels, READER)["predictions"]
    confidence = float(np.mean([t["confidence"] for t in tokens])) if tokens else 0.0
    eligible_mrz = {"mrz_line0", "mrz_line1"} <= {f["author_key"] for f in rec["fields"]}
    mrz_decision = mrz_gate(tokens, eligible_mrz)
    conf_decision = bool(tokens and confidence >= threshold)
    qual_decision = bool(quality)
    return {
        "tokens": tokens,
        "confidence": confidence,
        "base_gates": {
            "quality": qual_decision,
            "confidence": conf_decision,
            "mrz": mrz_decision,
        },
        "mode": mode,
        "ocr_geometry_gate_seconds": time.perf_counter() - start,
    }


def dev_refs(rec):
    """Wrap pilot.refs, excluding only fields absent from publisher template annotations."""
    by_key = {f["author_key"]: f["value"] for f in rec["fields"]}
    if "number" in by_key:
        return refs(rec), False
    code = rec["document_type"]
    result = {}
    if code in DATE_FORMAT:
        for source, target in (("birth_date", "dob"), ("expiry_date", "expiry_date")):
            if source == "expiry_date" and code == "rus_internalpassport":
                continue
            truth = canonical_date(by_key[source], code)
            if truth is None:
                raise ValueError("Date reference outside declared source format")
            result[target] = {"kind": "date", "truth": truth}
    return result, True


def score_mode_rows(records, run_dir, arm, adapter_mode):
    by_id = {}
    times = []
    missing_author_number_ids = set()
    token_avail = {"scan": 0, "photo": 0}
    for i, rec in enumerate(records):
        obs = json.loads((run_dir / f"{i:03d}_{arm}.json").read_text(encoding="utf-8"))
        if obs["image_sha256"] != rec["sha256"]:
            raise ValueError(f"Checkpoint image mismatch at {i}")
        ident = rec["physical_document_id"]
        mod = rec["capture_modality"]
        kind = rec["document_type"]
        field_specs, missing_num = dev_refs(rec)
        if missing_num:
            missing_author_number_ids.add(ident)
        for role, spec in field_specs.items():
            if any(judge(prediction(role, t["text"], kind), spec)[0] == "correct" for t in obs["tokens"]):
                token_avail[mod] += 1
        preds = adapt_predictions(obs["tokens"], field_specs, kind, mode=adapter_mode)
        gates = dict(obs["base_gates"])
        gates["schema"] = schema(preds, field_specs)
        gates["combined"] = all(g is not False for g in gates.values())
        row = by_id.setdefault(ident, {
            "physical_document_id": ident,
            "document_type": kind,
            "split": "development",
            "fields": field_specs,
        })
        if row["fields"] != field_specs:
            raise ValueError("Conflicting references within physical ID")
        row[mod] = {
            "predictions": preds,
            "gates": gates,
            "confidence": obs["confidence"],
        }
        times.append(obs["ocr_geometry_gate_seconds"] + obs["quality_seconds"])
    return [by_id[k] for k in sorted(by_id)], times, len(missing_author_number_ids), token_avail


def two_capture_agreement_policy(rows):
    eligible_ids = len(rows)
    agreed_accept = agreed_harmful = agreed_same_wrong = 0
    for row in rows:
        sc, ph = row["scan"], row["photo"]
        if not (sc["gates"]["combined"] and ph["gates"]["combined"]):
            continue
        sv = {k: judge(sc["predictions"][k], spec) for k, spec in row["fields"].items()}
        pv = {k: judge(ph["predictions"][k], spec) for k, spec in row["fields"].items()}
        if all(sv[k][1] is not None and sv[k][1] == pv[k][1] for k in row["fields"]):
            agreed_accept += 1
            agreed_harmful += int(any(sv[k][0] != "correct" or pv[k][0] != "correct" for k in row["fields"]))
            agreed_same_wrong += sum(sv[k][0] == "wrong_value" and pv[k][0] == "wrong_value" for k in row["fields"])
    return {
        "eligible_physical_ids": eligible_ids,
        "accepted_ids": agreed_accept,
        "coverage": agreed_accept / eligible_ids if eligible_ids else None,
        "harmful_ids": agreed_harmful,
        "accepted_id_risk": agreed_harmful / agreed_accept if agreed_accept else None,
        "id_harmful_pass_prevalence": agreed_harmful / eligible_ids if eligible_ids else None,
        "same_wrong_fields_among_agreed": agreed_same_wrong,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score-only", action="store_true")
    parser.add_argument("--run-dir", type=Path)
    args = parser.parse_args()

    verify_frozen_protocol()
    records = [json.loads(line) for line in MANIFEST.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if len(records) != 60:
        raise ValueError(f"Expected 60 captures (30 IDs), found {len(records)}")
    if json.loads((MRZ / "package.json").read_text())["version"] != "5.0.2":
        raise ValueError("Unexpected MRZ package version")

    ckpt = Settings().quality_model
    paths = [
        MANIFEST, LOCK, ckpt, Path(__file__),
        MODULE / "field_adapter.py", MODULE / "pilot.py", MODULE / "score.py",
        Path("research/recovery_runtime.py"), Path("research/e2e_pipeline.py"),
        Path("research/cache/upstream/latin_PP-OCRv5_rec_mobile.onnx"),
        Path("research/cache/upstream/rapidocr-1.4.4.whl"),
        Path("research/cache/docaligner/fastvit_sa24.onnx"),
        Path("research/evidence_contract/local/g11_20261206/package-lock.json"),
    ]
    signature = hashlib.sha256(json.dumps([digest(p) for p in paths]).encode()).hexdigest()
    if args.run_dir:
        out_dir = args.run_dir
        run_cfg = json.loads((out_dir / "run.json").read_text(encoding="utf-8"))
        if run_cfg["files"]["dev_captures.jsonl"] != digest(MANIFEST):
            raise ValueError("Run directory manifest hash mismatch")
        signature = run_cfg["signature"]
    else:
        out_dir = DEV_ROOT / ("dev_modular_" + signature[:12])
        out_dir.mkdir(parents=True, exist_ok=True)
        write_once(
            out_dir / "run.json",
            json.dumps({"files": {p.name: digest(p) for p in paths}, "reader": READER, "signature": signature}, indent=2),
        )

    if not args.score_only:
        torch.set_num_threads(2)
        quality_engine = QualityAssessment(ckpt)
        engine = RecoveryEngine()
        threshold = json.loads(LOCK.read_text())["review_thresholds"][READER]["fixed_completion"]
        for i, rec in enumerate(records):
            img_path = Path(rec["image_path"])
            if digest(img_path) != rec["sha256"]:
                raise ValueError(f"Image hash mismatch at {i}")
            img = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError(f"Image decode failed at {i}")
            t0 = time.perf_counter()
            quality = quality_engine.run(img)["passed"]
            q_time = time.perf_counter() - t0
            for arm in ("predicted", "oracle"):
                dest = out_dir / f"{i:03d}_{arm}.json"
                if dest.exists():
                    existing = json.loads(dest.read_text(encoding="utf-8"))
                    if existing["image_sha256"] != rec["sha256"]:
                        raise ValueError("Existing checkpoint image mismatch")
                    continue
                obs = observe_ocr_and_gates(engine, img, rec, quality, arm, threshold)
                obs.update(image_sha256=rec["sha256"], quality_seconds=q_time)
                write_once(dest, json.dumps(obs, ensure_ascii=False))
            print(f"Completed dev capture {i + 1}/{len(records)}", file=sys.stderr, flush=True)

    td3 = {r["physical_document_id"] for r in records if r["MRZ_applicability"]}
    arms = {}
    rows_by_key = {}
    missing_num_ids = 0
    for key, arm, mode in (
        ("predicted_original", "predicted", "original"),
        ("predicted_combined_strict", "predicted", "combined_strict"),
        ("predicted_combined_domain", "predicted", "combined_domain"),
        ("oracle_combined_domain", "oracle", "combined_domain"),
    ):
        rows, times, missing_num_ids, token_avail = score_mode_rows(records, out_dir, arm, mode)
        rows_by_key[key] = rows
        rep = analyze(rows, td3)
        sc_ok = rep["critical_field_accuracy"]["scan"]["n"]
        ph_ok = rep["critical_field_accuracy"]["photo"]["n"]
        tot_d = rep["field_pairs"] * 2
        rep["overall_critical_field_accuracy"] = {
            "n": sc_ok + ph_ok,
            "d": tot_d,
            "rate": (sc_ok + ph_ok) / tot_d,
        }
        rep["exact_label_free_standalone_tokens"] = token_avail
        rep["two_capture_agreement_diagnostic"] = two_capture_agreement_policy(rows)
        rep["observed_seconds_sum"] = sum(times)
        rep["observed_seconds_median"] = float(np.median(times))
        arms[key] = rep

    report = {
        "scope": "G13.10-D independent unexposed development panel (30 IDs / 60 captures)",
        "manifest_sha256": digest(MANIFEST),
        "run_signature": signature,
        "frozen_hashes": FROZEN_HASHES,
        "attrition": 0,
        "author_annotation_defects": {
            "lva_passport_missing_number_ids": missing_num_ids,
            "note": "One MIDV-2020 lva_passport template lacks author 'number' annotation; dob and expiry_date remain eligible.",
        },
        "arms": arms,
        "comparisons": {
            "domain_vs_original": compare(rows_by_key["predicted_original"], rows_by_key["predicted_combined_domain"]),
            "strict_vs_original": compare(rows_by_key["predicted_original"], rows_by_key["predicted_combined_strict"]),
            "oracle_vs_predicted_domain": compare(rows_by_key["predicted_combined_domain"], rows_by_key["oracle_combined_domain"]),
            "domain_vs_original_matched_confidence": matched_gate_budget(
                rows_by_key["predicted_original"], rows_by_key["predicted_combined_domain"], "confidence"
            ),
            "domain_vs_oracle_matched_combined": matched_gate_budget(
                rows_by_key["predicted_combined_domain"], rows_by_key["oracle_combined_domain"], "combined"
            ),
        },
    }
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
