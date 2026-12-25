"""Development-only comparison and publication receipt."""
import argparse
from collections import Counter
import json
import re

from research.v2_common import KEYS
from .qualification import MAX_TOKENS, PANELS, ROOT, ROLES, aggregate, mapped_field, observed_rows, records, vlm_fields
from .score import judge
from .stats_correction import exact_clopper_pearson, stratified_cluster_ratio_ci
from .vlm import strict_object


def requested_projection(text, allowed_keys=None):
    """Parse one intact object and project onto the three requested roles."""
    framed = re.fullmatch(r"```(?:json)?\s*(\{.*\})\s*```", text.strip(), re.I | re.S)
    obj = strict_object(framed[1] if framed else text)
    if obj is None or (allowed_keys is not None and set(obj).difference(allowed_keys)):
        return vlm_fields("")
    return vlm_fields(json.dumps({role: obj[role] for role in ROLES if role in obj}))


def legacy_projection(text):
    return requested_projection(text, KEYS)


PROJECTIONS = {
    "partial-42-legacy-projection": legacy_projection,
    "partial-42-projected": requested_projection,
}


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
        raw = json.loads((ROOT / "partial-42" / panel / f"{index:03d}.json").read_bytes())
        obj = strict_object(raw["text"])
        counts["valid_json_objects"] += obj is not None
        counts["objects_with_unexpected_keys"] += obj is not None and bool(set(obj) - set(ROLES))
        counts["objects_with_all_requested_keys"] += obj is not None and set(obj) == set(ROLES)
        for k, spec in row["fields"].items():
            pred = cap["predictions"][k]
            if pred["status"] != "value":
                continue
            status, _ = judge(pred, spec)
            supported = any(mapped_field(k, t["text"]) == pred for t in ocr["tokens"])
            counts[f"{status}_value_total"] += 1
            counts[f"{status}_value_with_standalone_auxiliary_match"] += supported
    return dict(counts)


def publishable(arms, compare_modern=False):
    results = aggregate(arms, PROJECTIONS)
    for panel in PANELS:
        source, _, _ = observed_rows("rapid-v5", panel)
        for arm in arms:
            parser = PROJECTIONS.get(arm)
            rows, _, _ = observed_rows("partial-42" if parser else arm, panel,
                                        parser or vlm_fields)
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
                native_arm = "partial-42" if parser else {"pp-v6-original-kie": "pp-v6-medium"}.get(arm, arm)
                r["frozen_run"] = json.loads((ROOT / native_arm / panel / "run.json").read_bytes())
            if arm == "partial-42" or parser:
                r["auxiliary_rapid_token_support"] = vlm_auxiliary(rows, panel)
                r["generation_max_new_tokens"] = MAX_TOKENS
                if compare_modern:
                    from .pilot_analysis import compare, matched_gate_budget
                    v6, _, _ = observed_rows("pp-v6-medium", panel)
                    r["versus_v6_medium"] = dict(
                        transitions=compare(v6, rows),
                        budget=matched_gate_budget(v6, rows, "combined"),
                        delta_by_modality={m: system_effect(v6, rows, m) for m in ("scan", "photo")},
                    )
            # Curves can be reconstructed from aggregate risk budgets and local scored rows.
            r.pop("capture_risk_coverage")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arms", nargs="+", choices=("rapid-v5", "pp-v6-medium", "pp-v6-original-kie",
                                                    "partial-42", *PROJECTIONS))
    parser.add_argument("--compare-modern", action="store_true", help="Also pair Vintern against PP-OCRv6")
    args = parser.parse_args()
    print(json.dumps(publishable(args.arms, args.compare_modern), indent=2, sort_keys=True, allow_nan=False))
