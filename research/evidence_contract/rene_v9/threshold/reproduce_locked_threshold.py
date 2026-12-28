"""Locked cutoff comparison from aggregate transitions and physical-ID frequencies."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import binom, t

HERE = Path(__file__).resolve().parent


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def csv_out(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def json_out(path, payload):
    path.write_text(json.dumps(payload, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def transitions(block, size):
    counts = block["joint"]
    arms = {"transfer": [0, 0], "refit": [0, 0]}
    for edge, n in counts.items():
        old, new = edge.split("_to_")
        require(type(n) is int and n >= 0, "Invalid count")
        a, b = old.split("_"), new.split("_")
        require(a[1] == b[1] and a[1] in ("correct", "error"), "Different V6 outcomes")
        require(a[0] in ("accept", "reject") and b[0] in ("accept", "reject"), "Missing decision")
        require(not (n and a[0] == "reject" and b[0] == "accept"), "Non-nested admissions")
        for key, pair in zip(arms, (a, b)):
            if pair[0] == "accept":
                arms[key][int(pair[1] == "error")] += n
    require(sum(counts.values()) == size, "Incomplete transition table")
    record = dict(captures=size)
    for arm, (c, e) in arms.items():
        record.update({arm+"_correct": c, arm+"_error": e, arm+"_coverage": (c+e)/size,
                       arm+"_accepted_risk": e/(c+e) if c+e else None})
    return dict(record, extra_correct=arms["transfer"][0]-arms["refit"][0],
                extra_errors=arms["transfer"][1]-arms["refit"][1])


def frequencies(block, sizes):
    event = block["event_detail"]["marginal_error"]
    m = event["captures"]
    require(event["physical_ids"] == m == sum(event["by_type"].values()),
            "An affected ID may contribute both captures. Frequencies not identified")
    require(set(event["by_type"]) <= set(sizes), "Unknown document type")
    groups = []
    for kind, n in sorted(sizes.items()):
        h = event["by_type"].get(kind, 0)
        require(n > 1 and type(h) is int and 0 <= h <= n, "Bad stratum")
        joint = block["strata"]["type/"+kind]
        require(transitions(joint, 2*n)["extra_errors"] == h, "Type totals conflict")
        s, ss = h/2, h/4
        groups.append(dict(document_type=kind, n_j=n, n_D0=n-h, n_Dhalf=h, n_D1=0, sum_D=s,
                           sum_D_squared=ss, mean_D=s/n, sample_variance_D=(ss-s*s/n)/(n-1)))
    return groups


def estimate(groups):
    n = sum(r["n_j"] for r in groups)
    df = n-len(groups)
    effect = sum(r["sum_D"] for r in groups) / n
    se = math.sqrt(sum(r["n_j"]*r["sample_variance_D"] for r in groups))/n
    half = float(t.ppf(.975, df))*se
    return dict(estimate=effect, stratified_cluster_se=se, df=df, lo=effect-half, hi=effect+half)


def bootstrap(groups, lock):
    draws = lock["bootstrap_draws"]
    rng = np.random.default_rng(lock["bootstrap_seed"])
    pmf = np.array([1.0])
    total = np.zeros(draws)
    n_total = 0
    for g in groups:
        n, h = g["n_j"], g["n_Dhalf"]
        require(g["n_D1"] == 0, "Binomial reduction requires no two-event IDs")
        n_total += n
        weights = rng.multinomial(n, np.full(n, 1/n), size=draws)
        # This canonical ordering preserves the law but does not recover private ID indices.
        total += weights[:, n-h:].sum(axis=1)
        pmf = np.convolve(pmf, binom.pmf(np.arange(n+1), n, h/n))
    require(abs(pmf.sum()-1) < 1e-10, "Convolution lost mass")
    quantiles = np.searchsorted(np.cumsum(pmf), [.025, .975]) / (2*n_total)
    simulation = np.percentile(total / (2*n_total), [2.5, 97.5])
    return dict(draws=draws, valid=len(total), omitted=draws-len(total), seed=lock["bootstrap_seed"],
                rng=type(rng.bit_generator).__name__, numpy=np.__version__, order="type then zero before half",
                exact_law_percentiles=quantiles.tolist(), simulated_percentiles=simulation.tolist(),
                original_order_available=False)


def worst_case(k, n, extra):
    """Fixed total extra errors. Maximize 4n times the within-stratum residual sum of squares."""
    require(k > 0 and n >= 2 and 0 <= extra <= 2*k*n, "Impossible design")
    best = {0: 0}
    for _ in range(k):
        next_best = {}
        for used, val in best.items():
            for m in range(min(extra-used, 2*n)+1):
                # For m events the most concentrated allocation has floor(m/2) double IDs.
                candidate = val + n*(4*(m//2)+m%2)-m*m
                next_best[used+m] = max(candidate, next_best.get(used+m, -1))
        best = next_best
    N = k*n
    s = extra/2
    loose = (s-s*s/N)*n/((n-1)*N*N)
    sharp = best[extra]/(4*(n-1)*N*N)
    require(sharp <= loose+1e-15, "Inconsistent bounds")
    return {"continuous": loose, "discrete": sharp}


def run(artifact, output):
    lock = json.loads((HERE/"locked_inputs.json").read_bytes())
    data = json.loads((artifact/"data/se08r_aggregate.json").read_bytes())
    require(data["preinference_lock_sha256"] == lock["lock_sha256"], "Wrong lock")
    sizes = lock["enrollment"]["ids_by_type"]
    n, cap = data["physical_ids"], data["capture_count"]
    require(n == sum(sizes.values()) == lock["enrollment"]["physical_ids"] and
            cap == 2*n == lock["enrollment"]["captures"], "Enrollment")
    require(lock["thresholds"]["rapid-v5"]["cutoff"] < lock["thresholds"]["pp-v6-medium"]["cutoff"],
            "Incorrect threshold direction")
    require(len(set(sizes.values())) == 1, "Unequal strata")
    replay, moments, ci, boot = [], [], [], {}
    for policy in ("none", "common", "presence", "common_presence", "common_presence_seven"):
        block = data["policies"][policy]["same_target_cutoff_transfer_vs_requalified"]
        totals = transitions(block, cap)
        groups = frequencies(block, sizes)
        main = policy == "none"
        label = "LOCKED_CONFIRMATORY" if main else "RETROSPECTIVE_SENSITIVITY"
        replay.append(dict(policy=policy, evidence=label, **totals))
        moments.extend(dict(policy=policy, **r) for r in groups)
        result = estimate(groups)
        require(math.isclose(result["estimate"], totals["extra_errors"]/cap), "Different endpoints")
        ci.append(dict(policy=policy, evidence=label, **result))
        simulated = bootstrap(groups, lock["primary"])
        archived = [-x for x in reversed(block["paired_differences"]["harmful_prevalence"]["descriptive_95"])]
        boot[policy] = dict(simulated, archived_percentiles=archived,
                            endpoints_agree=bool(np.allclose(archived, simulated["simulated_percentiles"],
                                                             rtol=0, atol=1e-14)))
        if main:
            require(all(sum(g[k] for g in groups) == lock["overall_histogram"].get(v, 0)
                        for k, v in (("n_D0", "0.0"), ("n_Dhalf", "0.5"), ("n_D1", "1.0"))),
                    "Physical-ID histogram disagrees")
            require({r["document_type"]: r["n_Dhalf"] for r in groups} == lock["type_event_counts"],
                    "Per-type cross-check failed")
            reference = lock["check_only"]
            require(np.allclose([result[k] for k in ("estimate", "stratified_cluster_se", "lo", "hi")],
                                [reference["estimate"], reference["stratified_cluster_se"], *reference["t_95"]],
                                rtol=0, atol=1e-14), "Locked t reconstruction failed")
            require(np.allclose(reference["bootstrap_95"], archived, atol=1e-14, rtol=0)
                    and reference["valid_bootstrap_draws"] == simulated["valid"], "Wrong bootstrap target")
            variances = worst_case(len(groups), groups[0]["n_j"], totals["extra_errors"])
            bounds = {k: dict(variance=v, se=math.sqrt(v),
                              lower=float(result["estimate"]-t.ppf(.975, result["df"])*math.sqrt(v)))
                      for k, v in variances.items()}
    output.mkdir(exist_ok=True, parents=True)
    csv_out(output/"threshold_replay.csv", replay)
    csv_out(output/"threshold_sufficient_statistics.csv", moments)
    csv_out(output/"threshold_ci_reproduction.csv", ci)
    json_out(output/"threshold_bootstrap_results.json", boot)
    json_out(output/"threshold_assumptions.json", dict(
        evidence="POST_HOC_REANALYSIS", enrollment=lock["enrollment"], primary=lock["primary"],
        thresholds=lock["thresholds"], nested_transition_tables=True, distinct_affected_ids=True,
        paired_captures="Historical protocol and aggregate roster. Raw pairing unavailable.",
        repeated_outcomes="Same V6 outputs per locked implementation. Joint outcomes consistent.",
        per_capture_rescoring=False, development_recalibration=False, bounds=bounds))
    print(ci[0], boot["none"], bounds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.artifact or HERE.parents[3]/"reviewer_artifact_v8", args.output)
