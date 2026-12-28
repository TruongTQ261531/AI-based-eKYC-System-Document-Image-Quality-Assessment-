"""Reanalyse frozen deidentified scores. No OCR inference or refitting."""
import argparse
import csv
import gzip
import itertools
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


SEED, DRAWS = 20261215, 5000
POP = {
    "M519-TEST": ("m519", ""),
    "M519-PROSP": ("m519_prosp", ""),
    "M20-SHARED": ("m20", "_shared"),
    "M20-ALL": ("m20", "_all_1644"),
}
SIGNALS = {
    "B0": "B2_native_conf", "B1": None, "B2": None,
    "B3_card": "B0_mobilenet_clean", "B3_lap": "B1a_lap_var",
    "B3_edge": "B1b_tenengrad_cgdiqa", "B3_height": "B1c_crop_height",
    "B3_michelson": "B1d_michelson_contrast", "B4": "ABL_ab_codh_raw",
    "B5": "ABL_0q_flat_filter", "B6": "OUR_na_codh_t4_bin",
    "B7": "OUR_hybrid_stream_t4", "B8": "B4b_msce_gbdt_in_ver",
}
METRICS = ("auroc", "aurc", "risk_at_80", "error_ap")


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def ratio(a, b):
    return a / b if b else ""


def flat_mask(pixel, null, fixed, nonflat_counts):
    """Fields x readers. Return definite flat and unresolved subsets."""
    check(np.all((pixel >= 0) & (pixel <= 1) & (null >= 0) & (null <= 1)),
          "invalid headroom")
    check(np.all(null[fixed] == 0), "null score at fixed point")
    check(np.all((pixel == 0) | fixed | (pixel == null)), "incompatible headrooms")
    nonflat = (pixel > 0).any(axis=1)
    flat = ((pixel == 0) & (null > 0)).any(axis=1)
    check(not np.any(nonflat & flat), "inconsistent shared pixel gate")
    # Equality, not an imputation. No unknown non-flat fixed point can remain.
    check(np.array_equal(fixed[nonflat].sum(axis=0), nonflat_counts),
          "unresolved fixed-point gate")
    flat |= fixed.any(axis=1) & ~nonflat
    return flat, ~(flat | nonflat)


def metrics(y, s, weights):
    """Exact expected tie metrics under integer cluster multiplicities."""
    order = np.argsort(-s, kind="stable")
    starts = np.r_[0, np.flatnonzero(np.diff(s[order])) + 1]
    ranks = np.arange(1, weights.sum(axis=1).max() + 1)
    harmonic = np.r_[0.0, np.cumsum(1 / ranks)]
    out = []
    for w in np.array_split(weights, max(1, len(weights) // 64)):
        w = w[:, order]
        size = np.add.reduceat(w, starts, axis=1)
        good = np.add.reduceat(w * y[order], starts, axis=1)
        bad = size - good
        end = size.cumsum(axis=1)
        n = end[:, -1:]
        start = end - size
        cum_bad = bad.cumsum(axis=1)
        before = cum_bad - bad
        errors = cum_bad[:, -1:]
        correct = n - errors
        safe_size = np.maximum(size, 1)
        rate = bad / safe_size
        # Correct-vs-error pairs, high score means correct.
        auc = (good * (errors - cum_bad + 0.5 * bad)).sum(axis=1) / np.maximum(
            (correct * errors).ravel(), 1)
        # Expected cumulative errors within each tied block grow linearly.
        dh = harmonic[end] - harmonic[start]
        aurc = (rate * size + (before - rate * start) * dh).sum(axis=1) / n.ravel()
        k = np.maximum(np.rint(0.8 * n), 1)
        risk = (rate * np.clip(k - start, 0, size)).sum(axis=1) / k.ravel()
        # Reverse order for error AP. Conditional on a current error, the
        # expected preceding fraction within the tie is (bad-1)/(size-1).
        r = np.maximum(0, bad - 1) / np.maximum(1, size - 1)
        dh = harmonic[n - start] - harmonic[n - end]
        ap = (rate * (r * size + (errors - cum_bad + 1 - r * (n - end + 1)) * dh)
              ).sum(axis=1) / np.maximum(1, errors.ravel())
        block = np.column_stack((auc, aurc, risk, ap))
        block[(correct * errors).ravel() == 0, :] = np.nan
        out.append(block)
    return np.vstack(out)


def fields(path):
    groups = defaultdict(dict)
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            g = groups[r["suite"], r["field_id"]]
            check(r["reader"] not in g, "duplicate reader")
            g[r["reader"]] = r
    for g in groups.values():
        check(len(g) == 5 and len({(r["cluster_id"], r["in_m20_shared"])
                                   for r in g.values()}) == 1, "incomplete field")
    check(len(groups) == 3144, "field count")
    return groups


def analyse(agg, groups):
    tables = defaultdict(list)
    for pop, (suite, suffix) in POP.items():
        ref = agg[suite]["h1_h2_field_prediction" + suffix]
        engines = sorted(ref)
        records = [g for (name, _), g in sorted(groups.items())
                   if name == pop or (pop == "M20-SHARED" and name == "M20-ALL"
                                      and g[engines[0]]["in_m20_shared"])]
        def array(key):
            return np.array([[g[e][key] for e in engines] for g in records])
        n = len(records)
        pixel, null = array("h_0q_pixel_gate"), array("h_opt_t4")
        conf, labels, fixed = array("native_conf"), array("is_correct"), array("null_exact_fp")
        check(np.isin(labels, [0, 1]).all() and np.isin(fixed, [0, 1]).all()
              and np.isfinite(conf).all(), "invalid scores")
        fixed = fixed.astype(bool)
        flat, unknown = flat_mask(pixel, null, fixed,
                                  [ref[e]["null_exact_fp_nonflat"] for e in engines])
        check(np.all(conf[unknown] == 0), "gated confidence unidentified")
        check(unknown.sum() <= 2, "unexpected ambiguity")
        scenarios = {}
        for bits in itertools.product([False, True], repeat=int(unknown.sum())):
            mask = flat.copy()
            mask[unknown] = bits
            scenarios["".join(map(str, map(int, bits))) or "identified"] = mask
        clusters, ci = np.unique(array("cluster_id")[:, 0], return_inverse=True)
        m = len(clusters)
        rng = np.random.default_rng(SEED)
        multiplicity = rng.multinomial(m, np.full(m, 1 / m), size=DRAWS)
        weights = np.vstack((np.ones(n, dtype=int), multiplicity[:, ci]))
        for j, engine in enumerate(engines):
            y, fp, info = labels[:, j], fixed[:, j], ref[engine]
            check((n, m, y.sum(), fp.sum()) == (info["n_fields"], info["active_clusters"],
                  info["n_correct"], info["null_exact_fixed_points"]), "aggregate mismatch")
            key = dict(population=pop, reader=engine, n=n, clusters=m, correct=int(y.sum()))
            support = min(len(np.unique(ci[y == b])) for b in (0, 1))
            for scenario, mask in scenarios.items():
                tp = int(fp[mask].sum())
                rejected = int(y[mask].sum())
                count = int(mask.sum())
                tables["pixel_gate_confusion_matrix"].append(dict(**key,
                    category="POST_HOC_REANALYSIS", unknown_fields=int(unknown.sum()),
                    scenario=scenario, flat=count, fp_target_tp=tp, fp_target_fp=count-tp,
                    fp_target_fn=int(fp.sum())-tp, fp_target_tn=n-count-int(fp.sum())+tp,
                    fixed_point_recall=ratio(tp, fp.sum()),
                    fixed_point_fpr=ratio(count-tp, n-fp.sum()),
                    error_recall=ratio(count-rejected, n-y.sum()),
                    correct_rejected=rejected, correct_rejection_rate=ratio(rejected, y.sum()),
                    coverage=(n-count)/n, retained_risk=ratio(n-count-y.sum()+rejected, n-count)))
            scores = {"B0": conf[:, j], "B2": np.where(flat, 0., conf[:, j]),
                      "B5": pixel[:, j], "B6": null[:, j]}
            if not fp.any():
                scores["B4"] = null[:, j]
            cache, boot, points = {}, {}, {}
            for code, name in SIGNALS.items():
                maximum = {"B4": 12, "B5": 12, "B6": 13, "B7": 13}.get(code, 0)
                tables["query_accounting"].append(dict(**key, category="POST_HOC_REANALYSIS",
                    code=code, extra_ocr_max_per_crop=maximum, extra_ocr_max_total=n*maximum,
                    additional_null_calls_max=int(maximum == 13), measured_calls="unavailable"))
                variants = scenarios if code == "B1" else {"invariant": None}
                for scenario, mask in variants.items():
                    hist = info["metrics"][name] if name else {}
                    s = (~mask).astype(float) if code == "B1" else scores.get(code)
                    if s is None:
                        point = [hist[k] for k in METRICS[:3]] + [""]
                        tie = hist["max_tie_frac"]
                    else:
                        token = s.tobytes()
                        if token not in cache:
                            cache[token] = metrics(y, s, weights)
                        vals = cache[token]
                        point = vals[0]
                        boot[code, scenario] = vals
                        tie = np.unique(s, return_counts=True)[1].max() / n
                        if hist:
                            np.testing.assert_allclose(point[:3], [hist[k] for k in METRICS[:3]],
                                                       atol=1e-11, rtol=0)
                    points[code, scenario] = point
                    tables["cheap_baselines_results"].append(dict(**key, code=code,
                        historical_key=name or "", scenario=scenario,
                        category="POST_HOC_REANALYSIS" if s is not None else "HISTORICAL_DIAGNOSTIC",
                        source="field_replay" if s is not None else "aggregate_only",
                        coverage=round(.8*n)/n, max_tie_fraction=tie,
                        **dict(zip(METRICS, point))))
            for (a, scenario), first in points.items():
                if a == "B0":
                    continue
                b = "B0" if a == "B2" else "B2"
                second = points[b, "invariant"]
                for index, metric in enumerate(METRICS):
                    if first[index] == "":
                        continue
                    lo = hi = valid = ""
                    status = "aggregate_point_only"
                    if (a, scenario) in boot:
                        diff = (boot[a, scenario] - boot[b, "invariant"])[1:, index]
                        finite = diff[np.isfinite(diff)]
                        valid = len(finite)
                        status = "sparse"
                        if support >= 10 and valid >= 0.95 * DRAWS:
                            lo, hi = np.quantile(finite, [.025, .975])
                            status = "paired_percentile_unadjusted"
                    tables["cheap_baselines_contrasts"].append(dict(**key,
                        category="POST_HOC_REANALYSIS", scenario=scenario,
                        first=a, second=b, metric=metric, first_minus_second=first[index]-second[index],
                        min_class_clusters=support, valid_draws=valid, lo95=lo, hi95=hi, status=status))
        sensitivity(tables, agg, pop, suite, suffix, labels, null, engines,
                    {"clusters": ci, "shared": array("in_m20_shared")[:, 0]})
    hidden(tables, agg)
    return tables


def save(tables, out):
    out.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        with (out / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: f"{v:.12g}" if isinstance(v, float) else v
                                 for k, v in row.items()})


FORMAT = ("case_only", "whitespace_only", "punctuation_or_case", "date_format_parser_mismatch")
CONFUSABLE = ("homoglyph_confusion", "cross_script_homoglyph")
OTHER = ("truncation_or_extra_token", "empty_omission", "optical_character_corruption")


def sensitivity(tables, agg, pop, suite, suffix, labels, null, engines, ci):
    block = agg[suite]
    taxonomy = (block["h5_mechanisms_and_ablations"]["residual_taxonomy"]
                if suite == "m519" else block["h5_residual_taxonomy" +
                                               ("_all_1644" if suffix == "_all_1644" else "")])
    n = len(labels)
    for j, engine in enumerate(engines):
        key = dict(category="RETROSPECTIVE_SENSITIVITY", population=pop, reader=engine)
        t = taxonomy[engine]
        for label, counts, target in (
            ("all_errors", t["all_errors_breakdown"], labels[:, j] == 0),
            ("high_headroom", t["high_headroom_breakdown"],
             (labels[:, j] == 0) & (null[:, j] >= .65))):
            check(sum(counts.values()) == target.sum(), "taxonomy denominator")
            check(set(counts) <= set(FORMAT + CONFUSABLE + OTHER), "unknown category")
            detail = {k: counts.get(k, 0) for k in FORMAT + CONFUSABLE + OTHER}
            fmt = sum(detail[k] for k in FORMAT)
            confusable = sum(detail[k] for k in CONFUSABLE)
            if label == "high_headroom":
                check(fmt + confusable == t["non_optical_in_high_headroom"], "legacy grouping")
            tables["taxonomy_sensitivity"].append(dict(**key, subset=label,
                errors=int(target.sum()), **detail, historical_group=fmt+confusable,
                formatting_related=fmt, visually_confusable=confusable,
                other=int(target.sum())-fmt-confusable, mechanism_unresolved=int(target.sum())))
        for mode, tags in (
            ("historical_endpoint", ()), ("exclude_case_only", ("case_only",)),
            ("exclude_whitespace_only", ("whitespace_only",)),
            ("exclude_date_format", ("date_format_parser_mismatch",)),
            ("exclude_case_and_whitespace", FORMAT[:2]),
            ("exclude_formatting_group", FORMAT)):
            excluded = sum(t["all_errors_breakdown"].get(k, 0) for k in tags)
            errors = t["total_errors"] - excluded
            tables["semantic_sensitivity"].append(dict(**key, n=n, scenario=mode,
                disregarded_errors=excluded, remaining_errors=errors,
                residual_error_fraction=errors/n))
    old, new = engines.index("rapid_v5"), engines.index("pp_v6")
    subsets = [(pop, np.ones(n, dtype=bool))]
    if pop == "M20-ALL":
        subsets.append(("M20-ALL minus M20-SHARED", ~ci["shared"]))
    for subset, use in subsets:
        y5, y6 = labels[use, old], labels[use, new]
        tables["extraction_sensitivity"].append(dict(category="RETROSPECTIVE_SENSITIVITY",
            subset=subset, crops=len(y5), active_clusters=len(np.unique(ci["clusters"][use])),
            v5_correct=int(y5.sum()), v6_correct=int(y6.sum()),
            v5_to_v6_regressions=int((y5 > y6).sum()), recoveries=int((y6 > y5).sum()),
            v5_accuracy=y5.mean(), v6_accuracy=y6.mean()))


def hidden(tables, agg):
    study = agg["m20"]["end_to_end_and_se10"]
    def profiles(key):
        rows = study[key]
        check(all(list(x["roles"]) == ["id_number"] for x in rows), "unexpected roles")
        return [x["roles"]["id_number"] for x in rows]
    cases = profiles("se10_hidden_forensic")
    subset = [r for r in cases if r["error_mechanism"] != "case_only"]
    for scenario, rows in [("as_reported", cases), ("exclude_case_only", subset)]:
        tables["hidden_regression_sensitivity"].append(dict(category="RETROSPECTIVE_SENSITIVITY",
            scenario=scenario, original=len(cases), retained=len(rows),
            shared_box=sum(r["box_owner_v6"] == "shared" for r in rows),
            headroom_drop=sum(r["delta_codh_raw"] > 0 for r in rows),
            **{tag: sum(r["error_mechanism"] == tag for r in rows)
               for tag in ("case_only", "homoglyph_confusion", "truncation_or_extra_token")}))
    for mode, rows in [("hidden", cases), ("marginal", profiles("se10_marginal_forensic"))]:
        for tag in sorted({r["error_mechanism"] for r in rows}):
            for owner in sorted({r["box_owner_v6"] for r in rows if r["error_mechanism"] == tag}):
                count = sum(r["error_mechanism"] == tag and r["box_owner_v6"] == owner for r in rows)
                tables["failure_attribution_matrix"].append(dict(category="RETROSPECTIVE_SENSITIVITY",
                    subset=mode, v6_box=owner, discrepancy=tag, cases=count,
                    detection="unknown", recognition="unknown", parsing="unknown",
                    field_selection="unknown", unresolved=count))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scores", type=Path, required=True)
    p.add_argument("--aggregate", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    save(analyse(json.loads(args.aggregate.read_bytes()), fields(args.scores)), args.out)
