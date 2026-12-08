"""G13.11-D MRZ extraction and verification independence ablation.

Evaluates four extraction modes (viz_only, viz_priority_mrz_fallback,
mrz_assisted [G13.10-D combined_domain], mrz_only) and three MRZ verification
gate definitions (mrz_strict_2line, mrz_line2_checkdigit, viz_mrz_cross_check)
on the exact saved OCR tokens of both the 20-ID cached panel and 30-ID dev panel.
Zero new OCR calls; outputs aggregates only.
"""
import argparse
import json
from pathlib import Path
import re

from .field_adapter import (
    _extract_binding,
    _mrz_check_digit,
    extract_td3_mrz,
    parse_date_candidate,
)
from .pilot import DATE_FORMAT, canonical_date, prediction, refs, schema
from .pilot_analysis import analyze
from .score import judge

CACHED_MANIFEST = Path("research/evidence_contract/local/g13/captures.jsonl")
CACHED_RUN = Path("research/evidence_contract/local/g13/modular_2079243aed8e")
DEV_ROOT = Path("research/evidence_contract/local/g13/dev_panel")
DEV_MANIFEST = DEV_ROOT / "dev_captures.jsonl"
DEV_RUN = DEV_ROOT / "dev_modular_15a73ae74a63"


def dev_refs(rec):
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

EXTRACTION_MODES = ("viz_only", "viz_priority_mrz_fallback", "mrz_assisted", "mrz_only")


def extract_ablation_fields(tokens, mode):
    if mode not in EXTRACTION_MODES:
        raise ValueError(f"Unknown mode: {mode}")
    if mode == "viz_only":
        return _extract_binding(
            tokens,
            expanded_dates=True,
            use_multilingual_labels=True,
            use_mrz=False,
            use_domain_fallback=True,
        )
    if mode == "mrz_assisted":
        return _extract_binding(
            tokens,
            expanded_dates=True,
            use_multilingual_labels=True,
            use_mrz=True,
            use_domain_fallback=True,
        )
    if mode == "mrz_only":
        dates = [d for t in tokens if (d := parse_date_candidate(t.get("text", ""), expanded=True)) is not None]
        out, abstained = extract_td3_mrz(tokens, dates)
        statuses = {
            r: ("value" if r in out else ("abstained" if r in abstained else "missing"))
            for r in ("id_number", "dob", "expiry_date")
        }
        return out, statuses
    # viz_priority_mrz_fallback
    viz_out, viz_st = _extract_binding(
        tokens,
        expanded_dates=True,
        use_multilingual_labels=True,
        use_mrz=False,
        use_domain_fallback=True,
    )
    dates = [d for t in tokens if (d := parse_date_candidate(t.get("text", ""), expanded=True)) is not None]
    mrz_out, _ = extract_td3_mrz(tokens, dates)
    out = dict(viz_out)
    statuses = dict(viz_st)
    for r in ("id_number", "dob", "expiry_date"):
        if r not in out and r in mrz_out:
            out[r] = mrz_out[r]
            statuses[r] = "value"
    return out, statuses


def mrz_line2_checkdigit_gate(tokens, eligible):
    if not eligible:
        return None
    valid_lines = []
    for t in tokens:
        s = re.sub(r"\s+", "", str(t.get("text", "")).upper())
        if not re.fullmatch(r"[A-Z0-9<]{44}", s):
            continue
        if not (s[13:19].isdigit() and s[21:27].isdigit()):
            continue
        doc_ok = _mrz_check_digit(s[0:9]) == s[9]
        dob_ok = _mrz_check_digit(s[13:19]) == s[19]
        exp_ok = _mrz_check_digit(s[21:27]) == s[27]
        if doc_ok and dob_ok and exp_ok:
            valid_lines.append(s)
    return len(valid_lines) == 1


def viz_mrz_cross_check_gate(tokens, viz_preds, field_specs, eligible):
    """Independent cross-zone gate: requires valid TD3 Line 2 check digits AND
    exact agreement with visual-zone-only predictions on all eligible fields.
    """
    if not eligible:
        return None
    if not mrz_line2_checkdigit_gate(tokens, True):
        return False
    dates = [d for t in tokens if (d := parse_date_candidate(t.get("text", ""), expanded=True)) is not None]
    mrz_out, _ = extract_td3_mrz(tokens, dates)
    for role in field_specs:
        vp = viz_preds.get(role, {})
        if vp.get("status") != "value" or role not in mrz_out:
            return False
        if vp.get("value") != mrz_out[role]:
            return False
    return True


def evaluate_panel(records, run_dir, split_name, is_dev):
    td3 = {r["physical_document_id"] for r in records if r["MRZ_applicability"]}
    # Precompute viz_only predictions once per capture for viz_mrz_cross_check
    viz_cache = {}
    for i, rec in enumerate(records):
        raw = json.loads((run_dir / f"{i:03d}_predicted.json").read_text(encoding="utf-8"))
        field_specs = dev_refs(rec)[0] if is_dev else refs(rec)
        v_fields, v_statuses = extract_ablation_fields(raw["tokens"], "viz_only")
        viz_cache[i] = {
            k: ({"status": "abstained"} if v_statuses.get(k) == "abstained"
                else (prediction(k, v_fields[k], rec["document_type"]) if k in v_fields else {"status": "missing"}))
            for k in field_specs
        }

    out = {}
    for mode in EXTRACTION_MODES:
        by_id = {}
        for i, rec in enumerate(records):
            raw = json.loads((run_dir / f"{i:03d}_predicted.json").read_text(encoding="utf-8"))
            ident = rec["physical_document_id"]
            mod = rec["capture_modality"]
            kind = rec["document_type"]
            field_specs = dev_refs(rec)[0] if is_dev else refs(rec)
            fields, statuses = extract_ablation_fields(raw["tokens"], mode)
            preds = {
                k: ({"status": "abstained"} if statuses.get(k) == "abstained"
                    else (prediction(k, fields[k], kind) if k in fields else {"status": "missing"}))
                for k in field_specs
            }
            base = raw["base_gates"] if is_dev else raw["gates"]
            elig_mrz = bool(rec["MRZ_applicability"])
            mrz_strict = base["mrz"]
            mrz_l2 = mrz_line2_checkdigit_gate(raw["tokens"], elig_mrz)
            mrz_cross = viz_mrz_cross_check_gate(raw["tokens"], viz_cache[i], field_specs, elig_mrz)
            sch = schema(preds, field_specs)
            gates = {
                "quality": base["quality"],
                "confidence": base["confidence"],
                "schema": sch,
                "mrz_strict_2line": mrz_strict,
                "mrz_line2_checkdigit": mrz_l2,
                "viz_mrz_cross_check": mrz_cross,
                "combined": all(g is not False for g in (base["quality"], base["confidence"], sch, mrz_strict)),
                "combined_line2_mrz": all(g is not False for g in (base["quality"], base["confidence"], sch, mrz_l2)),
                "combined_cross_zone": all(g is not False for g in (base["quality"], base["confidence"], sch, mrz_cross)),
            }
            row = by_id.setdefault(ident, {
                "physical_document_id": ident,
                "document_type": kind,
                "split": split_name,
                "fields": field_specs,
            })
            row[mod] = {"predictions": preds, "gates": gates, "confidence": raw["confidence"]}

        rows = [by_id[k] for k in sorted(by_id)]
        rep = analyze(rows, td3)
        sc_ok = rep["critical_field_accuracy"]["scan"]["n"]
        ph_ok = rep["critical_field_accuracy"]["photo"]["n"]
        tot_d = rep["field_pairs"] * 2
        rep["overall_critical_field_accuracy"] = {"n": sc_ok + ph_ok, "d": tot_d, "rate": (sc_ok + ph_ok) / tot_d}
        out[mode] = {
            "overall_critical_field_accuracy": rep["overall_critical_field_accuracy"],
            "critical_field_accuracy": rep["critical_field_accuracy"],
            "paired_field_accuracy_effect": rep["paired_field_accuracy_effect"],
            "scan_to_photo_given_correct_scan": rep["scan_to_photo_given_correct_scan"],
            "photo_to_scan_given_correct_photo": rep["photo_to_scan_given_correct_photo"],
            "field_output_states": rep["field_output_states"],
            "mrz_stratum": {
                "mrz_td3": rep["strata"]["mrz/td3"],
                "mrz_inapplicable": rep["strata"]["mrz/inapplicable"],
            },
            "capture_gates": rep["capture_gates"],
            "combined_harmful_pass_prevalence_either_capture_per_id": rep["combined_harmful_pass_prevalence_either_capture_per_id"],
        }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    cached_recs = [json.loads(l) for l in CACHED_MANIFEST.read_bytes().splitlines() if l.strip()]
    dev_recs = [json.loads(l) for l in DEV_MANIFEST.read_bytes().splitlines() if l.strip()]
    report = {
        "scope": "G13.11-D MRZ extraction and verification independence ablation (no new OCR)",
        "cached_20id_40cap": evaluate_panel(cached_recs, CACHED_RUN, "pilot", is_dev=False),
        "dev_30id_60cap": evaluate_panel(dev_recs, DEV_RUN, "development", is_dev=True),
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
