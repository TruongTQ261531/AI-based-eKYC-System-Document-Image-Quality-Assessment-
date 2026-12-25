"""Aggregate one private G13 pilot, optionally comparing a second reader/geometry."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

if __package__:
    from .score import MODALITIES, evaluate, judge, rate
else:
    from score import MODALITIES, evaluate, judge, rate


def load_rows(path):
    with path.open(encoding="utf-8-sig") as stream:
        rows = [json.loads(line) for line in stream if line.strip()]
    evaluate(rows)  # Enforce the paired development-only schema and uniqueness.
    return sorted(rows, key=lambda row: row["physical_document_id"])


def stratified_delta(rows):
    # Preserve both modalities and all fields together for each sampled ID.
    strata = defaultdict(list)
    for row in rows:
        successes = [
            sum(judge(row[m]["predictions"][f], spec)[0] == "correct"
                for f, spec in row["fields"].items()) for m in MODALITIES
        ]
        strata[row["document_type"]].append((successes[1] - successes[0], len(row["fields"])))
    rng = np.random.default_rng(20261207)
    totals = np.zeros((10000, 2))
    for name in sorted(strata):
        a = np.asarray(strata[name])
        totals += a[rng.integers(len(a), size=(len(totals), len(a)))].sum(axis=1)
    lo, hi = np.percentile(100 * totals[:, 0] / totals[:, 1], [2.5, 97.5])
    numerator, denominator = np.concatenate(list(strata.values())).sum(axis=0)
    return dict(photo_minus_scan_pp=100 * numerator / denominator,
                exploratory_cluster_percentile_95_pp=[float(lo), float(hi)])


def breakdown(rows, td3_ids=None):
    """Keep capture gates on the full extraction; slice accuracy only."""
    counts = defaultdict(lambda: [0, 0, 0])
    for row in rows:
        for field, spec in row["fields"].items():
            correct = [judge(row[m]["predictions"][field], spec)[0] == "correct" for m in MODALITIES]
            groups = ["field/" + field, "type/" + row["document_type"]]
            if td3_ids is not None:
                groups.append("mrz/td3" if row["physical_document_id"] in td3_ids else "mrz/inapplicable")
            for group in groups:
                c = counts[group]
                c[0] += correct[0]
                c[1] += correct[1]
                c[2] += 1
    return {k: dict(scan=rate(s, n), photo=rate(p, n)) for k, (s, p, n) in sorted(counts.items())}


def compare(rows, other):
    if len(rows) != len(other):
        raise ValueError("Panel sizes differ")
    fixes = losses = failures = correct = newly_harmful = resolved_harmful = 0
    for a, b in zip(rows, other):
        if any(a[k] != b[k] for k in ("physical_document_id", "split", "document_type", "fields")):
            raise ValueError("Paired evidence frames differ")
        for m in MODALITIES:
            outcomes = []
            for row in (a, b):
                outcomes.append([judge(row[m]["predictions"][f], s)[0] == "correct"
                                 for f, s in row["fields"].items()])
            before, after = outcomes
            failures += before.count(False)
            correct += before.count(True)
            fixes += sum(y and not x for x, y in zip(before, after))
            losses += sum(x and not y for x, y in zip(before, after))
            ha = not all(before) and a[m]["gates"]["combined"]
            hb = not all(after) and b[m]["gates"]["combined"]
            newly_harmful += hb and not ha
            resolved_harmful += ha and not hb
    return dict(error_to_correct=rate(fixes, failures), correct_to_error=rate(losses, correct),
                net_field_accuracy_change_pp=100 * (fixes - losses)/(failures + correct),
                newly_harmful_captures=newly_harmful, resolved_harmful_captures=resolved_harmful)


def analyze(rows, td3_ids=None):
    out = evaluate(rows)
    # Confidence thresholds stay private. Report risk and coverage at tied operating points.
    for point in out["capture_risk_coverage"] or []:
        point.pop("threshold")
    primary = out["combined_harmful_pass_prevalence_either_capture_per_id"]
    interval = binomtest(primary["n"], primary["d"]).proportion_ci(method="exact")
    out.update(descriptive_iid_binomial_95=[interval.low, interval.high],
               paired_field_accuracy_effect=stratified_delta(rows), strata=breakdown(rows, td3_ids))
    return out


def matched_gate_budget(rows, other, gate):
    """Common gate on paired captures; uniform review of surplus accepted cases.

    All ties among accepted captures are exchangeable for this policy. The
    reported risks are expectations over that lottery, not scored selections.
    """
    compare(rows, other)
    panel = []
    for a, b in zip(rows, other):
        for m in MODALITIES:
            pair = []
            for row in (a, b):
                accept = row[m]["gates"][gate]
                error = any(judge(row[m]["predictions"][f], s)[0] != "correct"
                            for f, s in row["fields"].items())
                pair.append((accept, error))
            if all(accept is not None for accept, _ in pair):
                panel.append(pair)
    counts = [sum(pair[i][0] for pair in panel) for i in (0, 1)]
    target = min(counts)
    return dict(common_eligible_captures=len(panel), accepted_counts=counts,
                matched_coverage=rate(target, len(panel)),
                expected_accepted_capture_risks=[
                    rate(sum(pair[i][0] and pair[i][1] for pair in panel), counts[i]) if target
                    else rate(0, 0) for i in (0, 1)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--alternative", type=Path)
    parser.add_argument("--common-gate", help="Shared deterministic gate for a matched review budget")
    args = parser.parse_args()
    rows = load_rows(args.input)
    result = analyze(rows)
    if args.alternative:
        alt = load_rows(args.alternative)
        result["paired_alternative"] = compare(rows, alt)
        if args.common_gate:
            result["matched_budget"] = matched_gate_budget(rows, alt, args.common_gate)
    elif args.common_gate:
        parser.error("--common-gate requires --alternative")
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
