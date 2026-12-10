"""Development-only comparison and publication receipt."""
import argparse
from collections import Counter
import json

from .qualification import MAX_TOKENS, PANELS, ROOT, aggregate, mapped_field, observed_rows, records
from .score import judge
from .stats_correction import exact_clopper_pearson, stratified_cluster_ratio_ci


def fixed_budget_risk(rows):
    """Expected accepted risk when the cutoff crosses a tied native score."""
    seen = []
    for row in rows:
        for m in ("scan", "photo"):
            cap = row[m]
            if cap["confidence"] is None:
                return None
            bad = any(judge(cap["predictions"][k], s)[0] != "correct" for k, s in row["fields"].items())
            seen.append((cap["confidence"], int(bad)))
    seen.sort(reverse=True)
    result = []
    for fraction in (.10, .25, .5, .75, 1):
        k = int(len(seen) * fraction)
        cut = seen[k - 1][0]
        fixed = [err for score, err in seen if score > cut]
        tied = [err for score, err in seen if score == cut]
        expected_bad = sum(fixed) + (k - len(fixed)) * sum(tied) / len(tied)
        result.append(dict(accepted=k, eligible=len(seen), expected_errors=expected_bad,
                           expected_risk=expected_bad/k))
    return result


def system_effect(incumbent, candidate, modality):
    paired = []
    for before, after in zip(incumbent, candidate, strict=True):
        if any(before[k] != after[k] for k in ("physical_document_id", "fields", "document_type")):
            raise ValueError("Unequal paired comparison")
        # Reuse the physical-ID clustered ratio estimator for two systems on one capture.
        paired.append({**before, "scan": before[modality], "photo": after[modality]})
    return stratified_cluster_ratio_ci(paired)


def silent_error_composition(rows):
    totals = Counter()
    for row in rows:
        for m in ("scan", "photo"):
            cap = row[m]
            if not cap["gates"]["combined"]:
                continue
            states = [judge(cap["predictions"][k], spec)[0] for k, spec in row["fields"].items()]
            totals["accepted_correct"] += all(state == "correct" for state in states)
            totals["accepted_with_wrong_value"] += "wrong_value" in states
            totals["accepted_with_omission_only"] += "wrong_value" not in states and any(
                state != "correct" for state in states)
    return dict(totals)


def vlm_auxiliary(rows, panel):
    """Use the incumbent OCR as an auxiliary verifier on matched capture bytes."""
    _, cache, _, _ = PANELS[panel]
    by_id = {r["physical_document_id"]: r for r in rows}
    counts = Counter()
    for index, rec in enumerate(records(panel)):
        ocr = json.loads((cache / f"{index:03d}_predicted.json").read_bytes())
        if ocr["image_sha256"] != rec["sha256"]:
            raise ValueError("Auxiliary OCR input hashes differ")
        row = by_id[rec["physical_document_id"]]
        cap = row[rec["capture_modality"]]
        for k, spec in row["fields"].items():
            pred = cap["predictions"][k]
            if pred["status"] != "value":
                continue
            status, _ = judge(pred, spec)
            supported = any(mapped_field(k, t["text"]) == pred for t in ocr["tokens"])
            counts[f"{status}_value_total"] += 1
            counts[f"{status}_value_with_standalone_auxiliary_match"] += supported
    return dict(counts)


def publishable(arms):
    results = aggregate(arms)
    for panel in PANELS:
        source, _, _ = observed_rows("rapid-v5", panel)
        for arm in arms:
            rows, _, _ = observed_rows(arm, panel)
            r = results[panel][arm]
            r["native_confidence_budgets"] = fixed_budget_risk(rows)
            r["common_gate_accepted_composition"] = silent_error_composition(rows)
            r["single_capture_error_composition"] = {
                k: sum(c.get(k, 0) for c in r["field_output_states"].values())
                for k in ("correct", "missing", "malformed", "abstained", "wrong_value")
            }
            for m in ("scan", "photo"):
                counts = r["all_correct_by_modality"][m]
                counts["exact_95"] = exact_clopper_pearson(counts["n"], counts["d"])
            if arm != "rapid-v5":
                r["system_accuracy_delta_by_modality"] = {
                    m: system_effect(source, rows, m) for m in ("scan", "photo")
                }
                native_arm = "pp-v6-medium" if arm == "pp-v6-original-kie" else arm
                r["frozen_run"] = json.loads((ROOT / native_arm / panel / "run.json").read_bytes())
            if arm == "partial-42":
                r["auxiliary_rapid_token_support"] = vlm_auxiliary(rows, panel)
                r["generation_max_new_tokens"] = MAX_TOKENS
            # Curves can be reconstructed from aggregate risk budgets and local scored rows.
            r.pop("capture_risk_coverage")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arms", nargs="+", choices=("rapid-v5", "pp-v6-medium", "pp-v6-original-kie", "partial-42"))
    args = parser.parse_args()
    print(json.dumps(publishable(args.arms), indent=2, sort_keys=True, allow_nan=False))
