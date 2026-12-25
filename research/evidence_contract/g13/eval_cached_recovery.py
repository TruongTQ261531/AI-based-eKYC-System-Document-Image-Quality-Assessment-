"""G13.10-C cached parser re-evaluation on the frozen 20-ID / 40-capture OCR cache.

Preserves original image inputs, OCR tokens, confidences, predicted geometry,
GT eligibility, and scoring/gate policies. Outputs aggregate metrics only.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from .field_adapter import MODES, adapt_predictions
from .pilot import refs, schema
from .pilot_analysis import analyze, compare, load_rows, matched_gate_budget
from .score import MODALITIES, judge

ROOT = Path("research/evidence_contract/local/g13")
DEFAULT_RUN = ROOT / "modular_2079243aed8e"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def role_confusion_count(rows):
    confusions = 0
    for row in rows:
        fields = row["fields"]
        for m in MODALITIES:
            preds = row[m]["predictions"]
            for role, spec in fields.items():
                status, val = judge(preds[role], spec)
                if status == "wrong_value" and val is not None:
                    for other_role, other_spec in fields.items():
                        if other_role != role and other_spec["kind"] == spec["kind"]:
                            if judge(preds[role], other_spec)[0] == "correct":
                                confusions += 1
                                break
    return confusions


def two_capture_agreement_policy(rows):
    """Two-capture diagnostic policy: accept a physical ID only if both captures pass
    single-capture combined gate AND agree on all critical-field values.
    """
    eligible_ids = len(rows)
    agreed_accept = 0
    agreed_harmful = 0
    agreed_same_wrong_fields = 0
    for row in rows:
        s_cap, p_cap = row["scan"], row["photo"]
        if not (s_cap["gates"]["combined"] and p_cap["gates"]["combined"]):
            continue
        s_vals = {k: judge(s_cap["predictions"][k], spec) for k, spec in row["fields"].items()}
        p_vals = {k: judge(p_cap["predictions"][k], spec) for k, spec in row["fields"].items()}
        if all(s_vals[k][1] is not None and s_vals[k][1] == p_vals[k][1] for k in row["fields"]):
            agreed_accept += 1
            any_err = any(s_vals[k][0] != "correct" or p_vals[k][0] != "correct" for k in row["fields"])
            agreed_harmful += int(any_err)
            agreed_same_wrong_fields += sum(s_vals[k][0] == "wrong_value" and p_vals[k][0] == "wrong_value" for k in row["fields"])
    return {
        "eligible_physical_ids": eligible_ids,
        "accepted_ids": agreed_accept,
        "coverage": agreed_accept / eligible_ids if eligible_ids else None,
        "harmful_ids": agreed_harmful,
        "accepted_id_risk": agreed_harmful / agreed_accept if agreed_accept else None,
        "id_harmful_pass_prevalence": agreed_harmful / eligible_ids if eligible_ids else None,
        "same_wrong_fields_among_agreed": agreed_same_wrong_fields,
    }


def build_rows_for_mode(records, run, mode):
    by_id = {}
    for i, rec in enumerate(records):
        raw = read(run / f"{i:03d}_predicted.json")
        if raw["image_sha256"] != rec["sha256"]:
            raise ValueError("Cached observation image hash mismatch")
        ident = rec["physical_document_id"]
        modality = rec["capture_modality"]
        kind = rec["document_type"]
        field_specs = refs(rec)
        if mode == "original":
            preds = raw["predictions"]
            gates = dict(raw["gates"])
        else:
            preds = adapt_predictions(raw["tokens"], field_specs, kind, mode=mode)
            gates = {
                "quality": raw["gates"]["quality"],
                "confidence": raw["gates"]["confidence"],
                "mrz": raw["gates"]["mrz"],
                "schema": schema(preds, field_specs),
            }
            gates["combined"] = all(g is not False for g in gates.values())
        row = by_id.setdefault(ident, {
            "physical_document_id": ident,
            "document_type": kind,
            "split": "pilot",
            "fields": field_specs,
        })
        if row["fields"] != field_specs:
            raise ValueError("Conflicting references within physical ID")
        row[modality] = {
            "predictions": preds,
            "gates": gates,
            "confidence": raw["confidence"],
        }
    return [by_id[k] for k in sorted(by_id)]


def evaluate_cached(run=DEFAULT_RUN):
    manifest = ROOT / "captures.jsonl"
    config = read(run / "run.json")
    if config["files"]["captures.jsonl"] != sha(manifest):
        raise ValueError("Manifest hash mismatch")
    records = [json.loads(line) for line in manifest.read_bytes().splitlines() if line.strip()]
    td3 = {r["physical_document_id"] for r in records if r["MRZ_applicability"]}

    orig_saved = load_rows(run / "predicted.jsonl")
    orig_built = build_rows_for_mode(records, run, "original")
    if orig_built != orig_saved:
        raise ValueError("Rebuilt original rows do not match archived predicted.jsonl")

    # Verify binding audit aggregate token presence denominator (98/108).
    binding_agg = read(Path(__file__).parent / "binding_audit_aggregate.json")
    exact_token_present_total = binding_agg["total"]["exact_token_present"]

    results = {}
    built_by_mode = {}
    for mode in MODES:
        rows = orig_saved if mode == "original" else build_rows_for_mode(records, run, mode)
        built_by_mode[mode] = rows
        report = analyze(rows, td3)
        scan_ok = report["critical_field_accuracy"]["scan"]["n"]
        photo_ok = report["critical_field_accuracy"]["photo"]["n"]
        total_ok = scan_ok + photo_ok
        total_fields = report["field_pairs"] * 2
        report["overall_critical_field_accuracy"] = {
            "n": total_ok,
            "d": total_fields,
            "rate": total_ok / total_fields,
        }
        report["binding_efficiency_given_exact_token"] = {
            "n": total_ok,
            "d": exact_token_present_total,
            "rate": total_ok / exact_token_present_total,
            "note": "Ratio of correct outputs to 98 exact standalone OCR tokens; descriptive only.",
        }
        report["role_confusions"] = role_confusion_count(rows)
        report["two_capture_agreement_diagnostic"] = two_capture_agreement_policy(rows)
        if mode != "original":
            report["vs_original"] = compare(orig_saved, rows)
        results[mode] = report

    # Compare original vs best combined mode at matched schema/combined budgets
    comparisons = {
        "strict_vs_original_matched_confidence": matched_gate_budget(orig_saved, built_by_mode["combined_strict"], "confidence"),
        "domain_vs_original_matched_confidence": matched_gate_budget(orig_saved, built_by_mode["combined_domain"], "confidence"),
        "domain_vs_strict_matched_combined": matched_gate_budget(built_by_mode["combined_strict"], built_by_mode["combined_domain"], "combined"),
    }

    return {
        "scope": "Cached 20-ID / 40-capture exposed development panel ONLY (G13.10-C)",
        "manifest_sha256": sha(manifest),
        "modular_run_signature": config["signature"],
        "exact_standalone_ocr_tokens_total": exact_token_present_total,
        "modes": results,
        "matched_budget_comparisons": comparisons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=DEFAULT_RUN)
    args = parser.parse_args()
    print(json.dumps(evaluate_cached(args.run), sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
