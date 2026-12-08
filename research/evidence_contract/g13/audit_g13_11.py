"""G13.11-A independent empirical audit across cached 20-ID and dev 30-ID panels.

Independently verifies:
1. Frozen protocol hashes, manifest hashes, and 100/100 image + checkpoint SHA-256s.
2. Exact numerical parity against committed cached_recovery_aggregate.json and
   dev_recovery_aggregate.json.
3. Token-order determinism and zero GT/target leakage across all 100 captures.
4. Capture-condition balance, oracle orientation turns, and aggregate error anatomy.
Outputs aggregates only; zero raw identity fields.
"""
from collections import Counter
import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from .eval_cached_recovery import DEFAULT_RUN as CACHED_RUN, evaluate_cached
from .field_adapter import adapt_predictions, extract_fields, parse_date_candidate, parse_label_token
from .oracle_order import upright_turns
from .pilot import prediction, refs, schema
from .pilot_analysis import analyze, compare, matched_gate_budget
from .run_dev_pilot import (
    DEV_ROOT,
    FROZEN_HASHES,
    MANIFEST as DEV_MANIFEST,
    dev_refs,
    score_mode_rows,
    two_capture_agreement_policy,
)
from .score import judge

MODULE = Path(__file__).parent
CACHED_MANIFEST = Path("research/evidence_contract/local/g13/captures.jsonl")
DEV_RUN = DEV_ROOT / "dev_modular_15a73ae74a63"


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_images_and_checkpoints(records, run_dir, arms):
    checked_images = 0
    checked_checkpoints = 0
    for i, rec in enumerate(records):
        img_path = Path(rec["image_path"])
        if not img_path.exists():
            raise FileNotFoundError(f"Missing image: {img_path}")
        if sha(img_path) != rec["sha256"]:
            raise ValueError(f"Image SHA-256 mismatch at index {i}")
        checked_images += 1
        for arm in arms:
            ckpt = run_dir / f"{i:03d}_{arm}.json"
            data = json.loads(ckpt.read_text(encoding="utf-8"))
            if data["image_sha256"] != rec["sha256"]:
                raise ValueError(f"Checkpoint SHA-256 mismatch at {ckpt}")
            checked_checkpoints += 1
    return checked_images, checked_checkpoints


def strip_volatile(obj):
    if isinstance(obj, dict):
        return {
            k: strip_volatile(v)
            for k, v in obj.items()
            if k not in ("observed_seconds_sum", "observed_seconds_median")
        }
    if isinstance(obj, list):
        return [strip_volatile(x) for x in obj]
    return obj


def audit():
    # 1. Frozen code hashes
    hash_checks = {}
    for name, expected in FROZEN_HASHES.items():
        actual = sha(MODULE / name)
        hash_checks[name] = {"expected": expected, "actual": actual, "match": actual == expected}
        if actual != expected:
            raise ValueError(f"Frozen hash mismatch for {name}")

    # 2. Manifests, images, checkpoints
    cached_recs = [json.loads(l) for l in CACHED_MANIFEST.read_bytes().splitlines() if l.strip()]
    dev_recs = [json.loads(l) for l in DEV_MANIFEST.read_bytes().splitlines() if l.strip()]
    c_img, c_ckpt = verify_images_and_checkpoints(cached_recs, CACHED_RUN, ("predicted",))
    d_img, d_ckpt = verify_images_and_checkpoints(dev_recs, DEV_RUN, ("predicted", "oracle"))

    # 3. Independent parity recomputation
    committed_cached = json.loads((MODULE / "cached_recovery_aggregate.json").read_text(encoding="utf-8-sig"))
    recomputed_cached = evaluate_cached(CACHED_RUN)
    cached_parity = strip_volatile(committed_cached) == strip_volatile(recomputed_cached)
    if not cached_parity:
        raise ValueError("Cached recovery aggregate failed independent parity check")

    committed_dev = json.loads((MODULE / "dev_recovery_aggregate.json").read_text(encoding="utf-8-sig"))
    td3_dev = {r["physical_document_id"] for r in dev_recs if r["MRZ_applicability"]}
    recomputed_arms = {}
    rows_by_key = {}
    for key, arm, mode in (
        ("predicted_original", "predicted", "original"),
        ("predicted_combined_strict", "predicted", "combined_strict"),
        ("predicted_combined_domain", "predicted", "combined_domain"),
        ("oracle_combined_domain", "oracle", "combined_domain"),
    ):
        rows, _, _, tok_avail = score_mode_rows(dev_recs, DEV_RUN, arm, mode)
        rows_by_key[key] = rows
        rep = analyze(rows, td3_dev)
        sc_ok = rep["critical_field_accuracy"]["scan"]["n"]
        ph_ok = rep["critical_field_accuracy"]["photo"]["n"]
        tot_d = rep["field_pairs"] * 2
        rep["overall_critical_field_accuracy"] = {"n": sc_ok + ph_ok, "d": tot_d, "rate": (sc_ok + ph_ok) / tot_d}
        rep["exact_label_free_standalone_tokens"] = tok_avail
        rep["two_capture_agreement_diagnostic"] = two_capture_agreement_policy(rows)
        recomputed_arms[key] = rep
    recomputed_comps = {
        "domain_vs_original": compare(rows_by_key["predicted_original"], rows_by_key["predicted_combined_domain"]),
        "strict_vs_original": compare(rows_by_key["predicted_original"], rows_by_key["predicted_combined_strict"]),
        "oracle_vs_predicted_domain": compare(rows_by_key["predicted_combined_domain"], rows_by_key["oracle_combined_domain"]),
        "domain_vs_original_matched_confidence": matched_gate_budget(
            rows_by_key["predicted_original"], rows_by_key["predicted_combined_domain"], "confidence"
        ),
        "domain_vs_oracle_matched_combined": matched_gate_budget(
            rows_by_key["predicted_combined_domain"], rows_by_key["oracle_combined_domain"], "combined"
        ),
    }
    dev_parity = (
        strip_volatile(committed_dev["arms"]) == strip_volatile(recomputed_arms)
        and committed_dev["comparisons"] == recomputed_comps
    )
    if not dev_parity:
        raise ValueError("Dev recovery aggregate failed independent parity check")

    # 4. Leakage & token-order permutation invariance across all 100 captures
    sig_params = list(inspect.signature(extract_fields).parameters)
    if sig_params != ["tokens", "mode"]:
        raise ValueError(f"Unexpected extract_fields signature: {sig_params}")
    perm_matches = 0
    perm_total = 0
    for run_dir, recs in ((CACHED_RUN, cached_recs), (DEV_RUN, dev_recs)):
        for i, _ in enumerate(recs):
            tokens = json.loads((run_dir / f"{i:03d}_predicted.json").read_text(encoding="utf-8"))["tokens"]
            r1 = extract_fields(tokens, mode="combined_domain")
            r2 = extract_fields(list(reversed(tokens)), mode="combined_domain")
            perm_total += 1
            perm_matches += int(r1 == r2)

    # 5. Capture-condition balance, oracle turns, and oracle/predicted discrepancy anatomy (zero PII)
    pilot_conds = Counter(r["capture_condition"] for r in cached_recs if r["capture_modality"] == "photo")
    dev_conds = Counter(r["capture_condition"] for r in dev_recs if r["capture_modality"] == "photo")
    dev_turns = Counter((r["capture_modality"], upright_turns(np.float32(r["quad"]))) for r in dev_recs)

    pred_by_id = {r["physical_document_id"]: r for r in rows_by_key["predicted_combined_domain"]}
    orac_by_id = {r["physical_document_id"]: r for r in rows_by_key["oracle_combined_domain"]}
    oracle_transitions = []
    wrong_value_anatomy = []
    for i, rec in enumerate(dev_recs):
        pid = rec["physical_document_id"]
        mod = rec["capture_modality"]
        kind = rec["document_type"]
        spec_map, _ = dev_refs(rec)
        p_row = pred_by_id[pid][mod]
        o_row = orac_by_id[pid][mod]
        p_tokens = json.loads((DEV_RUN / f"{i:03d}_predicted.json").read_text(encoding="utf-8"))["tokens"]
        o_tokens = json.loads((DEV_RUN / f"{i:03d}_oracle.json").read_text(encoding="utf-8"))["tokens"]
        for role, spec in spec_map.items():
            pst, _ = judge(p_row["predictions"][role], spec)
            ost, _ = judge(o_row["predictions"][role], spec)
            if pst != ost:
                def has_tok(toks):
                    if role in ("dob", "expiry_date"):
                        return any(parse_date_candidate(t["text"], expanded=True) == spec["truth"] for t in toks)
                    return any(judge(prediction(role, t["text"].strip(), kind), spec)[0] == "correct" for t in toks)

                oracle_transitions.append({
                    "type": kind,
                    "modality": mod,
                    "role": role,
                    "condition": rec["capture_condition"],
                    "quad_turns": upright_turns(np.float32(rec["quad"])),
                    "predicted_status": pst,
                    "oracle_status": ost,
                    "pred_has_standalone_tok": has_tok(p_tokens),
                    "oracle_has_standalone_tok": has_tok(o_tokens),
                })
            for arm_lbl, st_val, toks, gates in (
                ("predicted", pst, p_tokens, p_row["gates"]),
                ("oracle", ost, o_tokens, o_row["gates"]),
            ):
                if st_val == "wrong_value":
                    # Check whether combined_strict would have abstained/missed (i.e. came from domain fallback)
                    strict_preds = adapt_predictions(toks, spec_map, kind, mode="combined_strict")
                    strict_st, _ = judge(strict_preds[role], spec)
                    wrong_value_anatomy.append({
                        "arm": arm_lbl,
                        "type": kind,
                        "modality": mod,
                        "role": role,
                        "condition": rec["capture_condition"],
                        "strict_mode_status": strict_st,
                        "gates": gates,
                        "same_type_token_exact_present": any(
                            t["text"].strip() == spec["truth"] for t in toks
                        ),
                    })

    return {
        "scope": "G13.11-A independent empirical audit",
        "frozen_hash_checks": hash_checks,
        "integrity": {
            "cached_manifest_sha256": sha(CACHED_MANIFEST),
            "cached_images_verified": c_img,
            "cached_checkpoints_verified": c_ckpt,
            "dev_manifest_sha256": sha(DEV_MANIFEST),
            "dev_images_verified": d_img,
            "dev_checkpoints_verified": d_ckpt,
            "cached_aggregate_exact_parity": cached_parity,
            "dev_aggregate_exact_parity": dev_parity,
        },
        "leakage_and_determinism": {
            "extract_fields_params": sig_params,
            "token_order_invariance": {"matched": perm_matches, "total": perm_total},
        },
        "capture_conditions_photo": {
            "cached_pilot_20ids": dict(sorted(pilot_conds.items())),
            "independent_dev_30ids": dict(sorted(dev_conds.items())),
        },
        "dev_quad_upright_turns": {f"{m}_turns_{t}": c for (m, t), c in sorted(dev_turns.items())},
        "oracle_vs_predicted_field_transitions": oracle_transitions,
        "wrong_value_anatomy": wrong_value_anatomy,
    }


def main():
    print(json.dumps(audit(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
