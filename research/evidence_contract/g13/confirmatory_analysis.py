"""Replay the locked confirmatory analyses from private paired checkpoints."""
from collections import Counter, defaultdict
import json
from statistics import median

import numpy as np
from scipy.stats import t

from .confirmatory_acquire import PRIVATE, refs_for
from .confirmatory_run import checkpoint, committed_lock, expected_checkpoint, validate_roster
from .gate_transfer import (ARMS, GATES, Bootstrap, accept, component_summary, gate_analysis, join,
                            scan_photo, stable_hash, stratify)
from .run_modular import mrz_gate
from .score import rate


def load(spec, lock_hash):
    arms = {name: {} for name in ARMS}
    failures, timing, modes = Counter(), defaultdict(list), Counter()
    paired_seconds, shared_pixels = 0.0, 0
    for i, row in enumerate(validate_roster(spec)):
        p = PRIVATE / "observations" / f"{i:03d}.json"
        saved = checkpoint(p, expected_checkpoint(i, row, lock_hash))
        paired_seconds += saved["seconds"]
        shared_pixels += saved["geometry"]["view_sha256"] is not None
        if saved["quality_failure"]:
            failures["shared_quality/" + saved["quality_failure"]] += 1
        modes[saved["geometry"]["mode"]] += 1
        fields = refs_for(row["document_type"], row["fields"])
        for name, out in saved["readers"].items():
            if out["failure"]:
                failures[name + "/" + out["failure"]] += 1
            timing[name].append(out["seconds"])
            identity = row["physical_document_id"]
            pair = arms[name].setdefault(identity, {"physical_document_id": identity,
                                                   "document_type": row["document_type"], "fields": fields})
            if pair["fields"] != fields:
                raise ValueError("Eligibility or scoring reference changed between captures")
            pair[row["capture_modality"]] = {
                "confidence": out["confidence"], "predictions": {role: out["predictions"][role] for role in fields},
                "gates": {**out["gates"], "td3_retrospective": mrz_gate(out["tokens"], row["MRZ_applicability"])},
            }
    cohort = join(*(list(arms[name].values()) for name in ARMS), "confirmatory")
    if sum(len(r.fields) for r in cohort) != spec["enrollment"]["eligible_fields"]:
        raise ValueError("Field eligibility differs from the locked inventory")
    return cohort, {"failure_counts": dict(failures), "geometry_modes": dict(modes),
                    "same_rectified_pixel_fingerprints": shared_pixels, "paired_compute_wall_seconds": paired_seconds,
                    "reader_wall_seconds": {k: {"sum": sum(v), "median": median(v)} for k, v in timing.items()}}


def decision(score, cutoff):
    return score is not None and accept(score, cutoff)


def metrics(indices, error, transferred, requalified):
    bad = error[indices]
    s, t = transferred[indices], requalified[indices]
    added, removed = s & ~t, t & ~s
    return {
        "captures": len(indices), "erroneous_captures": int(bad.sum()),
        "source_transfer": {"accepted": int(s.sum()), "erroneous": int((s & bad).sum()),
                            "correct": int((s & ~bad).sum()), "accepted_risk": rate(int((s & bad).sum()), int(s.sum()))},
        "target_requalified": {"accepted": int(t.sum()), "erroneous": int((t & bad).sum()),
                               "correct": int((t & ~bad).sum()), "accepted_risk": rate(int((t & bad).sum()), int(t.sum()))},
        "only_source_transfer": {"captures": int(added.sum()), "erroneous": int((added & bad).sum()),
                                 "correct": int((added & ~bad).sum()),
                                 "error_fraction": rate(int((added & bad).sum()), int(added.sum()))},
        "only_target_requalified": {"captures": int(removed.sum()), "erroneous": int((removed & bad).sum()),
                                    "correct": int((removed & ~bad).sum()),
                                    "error_fraction": rate(int((removed & bad).sum()), int(removed.sum()))},
        "signed_excess_admitted_error": rate(int((added & bad).sum() - (removed & bad).sum()), len(indices)),
    }


def primary(rows, transferred, requalified, bootstrap, margin):
    error = np.asarray([r.errors()[1] for r in rows])
    signed = error * (transferred.astype(int) - requalified.astype(int))
    clusters = defaultdict(lambda: defaultdict(list))
    for row, event in zip(rows, signed, strict=True):
        clusters[row.kind][row.identity].append(int(event))
    strata = [np.asarray([sum(v)/2 for v in by_id.values()]) for by_id in clusters.values()]
    n = sum(map(len, strata))
    draws = len(bootstrap.weights)
    value = float(signed.mean())
    se = float(np.sqrt(sum((len(group)/n)**2 * group.var(ddof=1) / len(group) for group in strata)))
    half = se * float(t.ppf(.975, n - len(strata)))
    delta = np.bincount(bootstrap.indices, weights=signed, minlength=n) / 2
    boot = (bootstrap.weights @ delta) / n
    interval = [value - half, value + half]
    all_indices = np.arange(len(rows))
    result = metrics(all_indices, error, transferred, requalified)
    result.update({
        "estimate": value, "stratified_cluster_se": se, "t_degrees_of_freedom": n - len(strata), "t_95": interval,
        "bootstrap_95": np.percentile(boot, [2.5, 97.5]).tolist(), "valid_bootstrap_draws": draws,
        "margin": margin, "signed_cluster_mean_distribution": dict(Counter(str(x) for x in delta)),
        "meaningful_positive_effect_supported": interval[0] > margin,
        "positive_practical_effect_excluded": interval[1] < margin and bool(np.any(delta)),
        "any_id_event_one_sided_95_upper_if_zero": float(1 - .05**(1 / n)) if not np.any(delta) else None,
        "sensitivity": {group: metrics(idx, error, transferred, requalified)
                        for group, idx in stratify(rows).items() if not group.startswith("panel/")},
        "leave_one_document_type_out": {kind: metrics(
            [i for i, r in enumerate(rows) if r.kind != kind], error, transferred, requalified)
            for kind in sorted(clusters)},
    })
    for name, mask in (("coverage", np.ones(len(rows), dtype=bool)), ("correct_admissions", ~error)):
        result[name + "_difference"] = bootstrap.paired(
            np.column_stack([requalified & mask, np.ones(len(rows)), transferred & mask, np.ones(len(rows))]))
    for name, mask in (("only_source_transfer", transferred & ~requalified),
                       ("only_target_requalified", requalified & ~transferred)):
        denom = bootstrap.weights @ np.bincount(bootstrap.indices, weights=mask, minlength=n)
        numer = bootstrap.weights @ np.bincount(bootstrap.indices, weights=mask & error, minlength=n)
        vals = numer[denom > 0] / denom[denom > 0]
        result[name]["bootstrap_95"] = np.percentile(vals, [2.5, 97.5]).tolist() if len(vals) else None
        result[name]["valid_bootstrap_draws"] = int(len(vals))
    return result


def matched(rows, bootstrap, strata):
    """Re-rank both readers within each resample and estimate risk differences at fixed budgets."""
    budgets = (50, 70, 80, 90)
    largest_copy = int(bootstrap.weights.max())
    tie = np.array([[int(stable_hash(f"ease-gate-confirm-v1/{r.identity}/{r.modality}/{copy}")[:16], 16)
                     for r in rows] for copy in range(largest_copy)], dtype=np.uint64)
    scores = np.array([[np.nan if r.scores[a] is None else r.scores[a] for r in rows] for a in range(2)])
    errors = np.array([r.errors() for r in rows]).T
    cohorts = len(rows)
    sizes = [cohorts * pct // 100 for pct in budgets]
    points = {}
    valid = np.isfinite(scores)
    for pct, size in zip(budgets, sizes, strict=True):
        selected, expectation = [], []
        for a in range(2):
            order = np.lexsort((tie[0], -scores[a]))
            order = order[valid[a, order]][:size]
            selected.append(set(map(int, order)))
            if len(order):
                cutoff = scores[a, order[-1]]
                above, tied = scores[a] > cutoff, scores[a] == cutoff
                expected = (errors[a, above].sum()
                            + (len(order) - above.sum()) * errors[a, tied].mean())
                expectation.append({"accepted": len(order), "cutoff_score": float(cutoff),
                                    "cutoff_tie_captures": int(tied.sum()), "expected_errors": float(expected)})
            else:
                expectation.append({"accepted": 0, "cutoff_score": None, "expected_errors": 0})
        pairs = [tuple(i in accepted for accepted in selected) for i in range(cohorts)]
        points[str(pct)] = gate_analysis(rows, pairs, None, strata)
        points[str(pct)]["uniform_cutoff_tie_sensitivity"] = dict(zip(ARMS, expectation))
    deltas = [[] for _ in sizes]
    for weights in bootstrap.weights:
        repeats = weights[bootstrap.indices]
        ii = np.repeat(np.arange(cohorts), repeats)
        starts = np.cumsum(repeats) - repeats
        copy = np.arange(cohorts) - starts[ii]
        ranked = [np.lexsort((tie[copy, ii], -score[ii])) for score in scores]
        for j, size in enumerate(sizes):
            selected = [ii[ix[valid[a, ii[ix]]][:size]] for a, ix in enumerate(ranked)]
            if all(len(group) == size for group in selected):
                deltas[j].append(float(errors[1, selected[1]].mean() - errors[0, selected[0]].mean()))
    for pct, values in zip(budgets, deltas, strict=True):
        points[str(pct)]["paired_accepted_risk_bootstrap_95"] = np.percentile(values, [2.5, 97.5]).tolist() if values else None
        points[str(pct)]["valid_bootstrap_draws"] = len(values)
    return points


def analyze(rows, spec):
    b = Bootstrap(rows, draws=spec["primary"]["bootstrap_draws"])
    strata = stratify(rows)
    s, t = (spec["thresholds"][arm]["cutoff"] for arm in ARMS)
    archived = spec["thresholds"]["archived_source_cutoff"]
    transferred = np.asarray([decision(r.scores[1], s) for r in rows])
    requalified = np.asarray([decision(r.scores[1], t) for r in rows])
    source = [decision(r.scores[0], s) for r in rows]
    confidence_policies = {
        "archived_cutoff": [tuple(decision(score, archived) for score in r.scores) for r in rows],
        "reader_specific_quantile": list(zip(source, map(bool, requalified), strict=True)),
        "source_quantile_transferred": list(zip(source, map(bool, transferred), strict=True)),
        "target_only_transfer_vs_requalification": list(zip(map(bool, transferred), map(bool, requalified), strict=True)),
    }
    return {
        "rq1": {**component_summary(rows, b),
                "strata": {group: component_summary([rows[i] for i in ix]) for group, ix in strata.items()},
                "scan_to_photo_by_reader": scan_photo(rows)},
        "rq2_primary": primary(rows, transferred, requalified, b, spec["primary"]["margin"]),
        "rq3": {
            "fixed_gates": {key: gate_analysis(rows, [r.gates[key] for r in rows], b, strata) for key in GATES},
            "confidence": {key: gate_analysis(rows, pairs, b, strata, target_only=key.startswith("target_only"))
                           for key, pairs in confidence_policies.items()},
            "matched_budgets": matched(rows, b, strata),
            "confidence_available": {a: sum(r.scores[i] is not None for r in rows) for i, a in enumerate(ARMS)},
        }
    }


def main():
    spec, lock_hash = committed_lock()
    rows, receipts = load(spec, lock_hash)
    print(json.dumps({"preinference_lock_sha256": lock_hash, "execution": receipts, **analyze(rows, spec)},
                     indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
