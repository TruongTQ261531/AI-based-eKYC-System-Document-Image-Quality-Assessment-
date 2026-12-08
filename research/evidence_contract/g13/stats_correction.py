"""G13.11-B statistical methodology correction for paired cross-capture eKYC studies.

Corrects four methodological deficiencies in G13.10:
1. Separates physical-ID-level independent inference (N=30) from capture-pooled
   counts (M=60), computing exact McNemar p-values, Newcombe-Wilson paired CIs,
   and cluster design effects (DEFF / ICC) for pooled capture metrics.
2. Replaces discrete n_h=3 percentile bootstrap CIs with stratified cluster ratio
   linearization (Cochran SE, t_{N-H}) alongside cluster bootstrap sensitivity.
3. Adds cluster-bootstrapped AURC / E-AURC comparisons for confidence selection.
4. Replaces naive r=0 power plug-ins and mixed-denominator Wilson formulas with
   bounded sensitivity grids, Bayesian predictive assurance over pilot uncertainty,
   and ID-level harmful-pass precision bounds.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import binom, binomtest, t as student_t

from .planning import expected_wilson_width
from .run_dev_pilot import DEV_ROOT, MANIFEST as DEV_MANIFEST, score_mode_rows
from .score import judge

DEV_RUN = DEV_ROOT / "dev_modular_15a73ae74a63"


def wilson_ci(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None]
    p = k / n
    denom = 1.0 + z**2 / n
    center = (p + z**2 / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z**2 / (4.0 * n**2)) / denom
    return [max(0.0, center - half), min(1.0, center + half)]


def exact_clopper_pearson(k, n):
    if n == 0:
        return [None, None]
    ci = binomtest(k, n).proportion_ci(method="exact")
    return [float(ci.low), float(ci.high)]


def newcombe_paired_ci(n00, n01, n10, n11, z=1.959963984540054):
    """Newcombe (1998) Method 10 / Tango asymptotic score-style paired difference CI
    for p_photo_err - p_scan_err = (n01 - n10) / N, accounting for pairing.
    """
    n = n00 + n01 + n10 + n11
    if n == 0:
        return [None, None]
    p1 = (n10 + n11) / n  # scan error
    p2 = (n01 + n11) / n  # photo error
    l1, u1 = wilson_ci(n10 + n11, n, z)
    l2, u2 = wilson_ci(n01 + n11, n, z)
    # Phi correlation between scan and photo error indicators
    denom = math.sqrt((n10 + n11) * (n00 + n01) * (n01 + n11) * (n00 + n10))
    phi = ((n11 * n00 - n10 * n01) / denom) if denom > 0 else 0.0
    theta_lo = math.sqrt(max(0.0, (p2 - l2)**2 - 2.0 * phi * (p2 - l2) * (u1 - p1) + (u1 - p1)**2))
    theta_hi = math.sqrt(max(0.0, (u2 - p2)**2 - 2.0 * phi * (u2 - p2) * (p1 - l1) + (p1 - l1)**2))
    diff = p2 - p1
    return [max(-1.0, diff - theta_lo), min(1.0, diff + theta_hi)]


def stratified_cluster_ratio_ci(rows):
    """Stratified cluster ratio estimator (Cochran) for photo_minus_scan_pp.

    Each ID i in stratum h contributes (y_{hi}, m_{hi}) where
    y_{hi} = photo_correct - scan_correct (in fields) and m_{hi} = eligible fields.
    """
    strata = defaultdict(list)
    for row in rows:
        sc = sum(judge(row["scan"]["predictions"][f], sp)[0] == "correct" for f, sp in row["fields"].items())
        ph = sum(judge(row["photo"]["predictions"][f], sp)[0] == "correct" for f, sp in row["fields"].items())
        strata[row["document_type"]].append((ph - sc, len(row["fields"])))

    Y_tot = sum(y for pairs in strata.values() for y, _ in pairs)
    M_tot = sum(m for pairs in strata.values() for _, m in pairs)
    R_hat = Y_tot / M_tot

    var_R = 0.0
    var_unstrat = 0.0
    n_total = sum(len(v) for v in strata.values())
    all_e = []
    for h, pairs in sorted(strata.items()):
        nh = len(pairs)
        eh = [y - R_hat * m for y, m in pairs]
        all_e.extend(eh)
        e_bar = sum(eh) / nh
        # Sample variance within stratum h (unbiased factor nh/(nh-1))
        s2_h = sum((e - e_bar)**2 for e in eh) / (nh - 1)
        var_R += nh * s2_h / (M_tot**2)
    e_bar_all = sum(all_e) / n_total
    s2_all = sum((e - e_bar_all)**2 for e in all_e) / (n_total - 1)
    var_unstrat = n_total * s2_all / (M_tot**2)

    se_strat_pp = 100.0 * math.sqrt(var_R)
    se_unstrat_pp = 100.0 * math.sqrt(var_unstrat)
    df_strat = n_total - len(strata)
    t_crit_strat = float(student_t.ppf(0.975, df_strat))
    t_crit_unstrat = float(student_t.ppf(0.975, n_total - 1))
    est_pp = 100.0 * R_hat
    return {
        "estimate_pp": est_pp,
        "stratified_se_pp": se_strat_pp,
        "stratified_df": df_strat,
        "stratified_t_95_pp": [est_pp - t_crit_strat * se_strat_pp, est_pp + t_crit_strat * se_strat_pp],
        "unstratified_se_pp": se_unstrat_pp,
        "unstratified_df": n_total - 1,
        "unstratified_t_95_pp": [est_pp - t_crit_unstrat * se_unstrat_pp, est_pp + t_crit_unstrat * se_unstrat_pp],
    }


def cluster_deff_and_ci(rows, indicator_fn):
    """Compute naive M=60 CI vs cluster-robust (DEFF-adjusted, N=30 IDs) CI
    for a capture-level binary indicator y_{im} in {0, 1} across m in (scan, photo).
    """
    vals = []
    id_means = []
    for row in rows:
        pair = [int(indicator_fn(row, m)) for m in ("scan", "photo")]
        vals.extend(pair)
        id_means.append(sum(pair) / 2.0)
    M = len(vals)
    N = len(rows)
    p = sum(vals) / M
    if p in (0.0, 1.0):
        return {
            "k": sum(vals), "M": M, "rate": p,
            "naive_wilson_95": wilson_ci(sum(vals), M),
            "cluster_deff": 1.0,
            "cluster_effective_n": float(M),
            "cluster_t_95": [p, p],
            "id_cluster_bootstrap_95": [p, p],
        }
    # Cluster variance of cluster mean (cluster size = 2 constant)
    s2_c = sum((ym - p)**2 for ym in id_means) / (N - 1)
    var_cluster = s2_c / N
    var_srs = p * (1.0 - p) / M
    deff = var_cluster / var_srs if var_srs > 0 else 1.0
    se_cluster = math.sqrt(var_cluster)
    t_crit = float(student_t.ppf(0.975, N - 1))
    # Also stratified cluster bootstrap across IDs
    strata = defaultdict(list)
    for row, ym in zip(rows, id_means):
        strata[row["document_type"]].append(ym)
    rng = np.random.default_rng(20261208)
    boot = np.zeros(10000)
    for h in sorted(strata):
        arr = np.asarray(strata[h])
        boot += arr[rng.integers(len(arr), size=(10000, len(arr)))].sum(axis=1)
    boot /= N
    lo_b, hi_b = np.percentile(boot, [2.5, 97.5])
    return {
        "k": sum(vals),
        "M": M,
        "rate": p,
        "naive_wilson_95": wilson_ci(sum(vals), M),
        "cluster_deff": float(deff),
        "cluster_icc_est": float(deff - 1.0),  # since cluster size m=2: DEFF = 1 + (2-1)*rho
        "cluster_effective_n": float(M / max(deff, 1e-9)),
        "cluster_t_95": [max(0.0, p - t_crit * se_cluster), min(1.0, p + t_crit * se_cluster)],
        "stratified_cluster_boot_95": [float(lo_b), float(hi_b)],
    }


def compute_aurc_from_pairs(items):
    """items: list of (confidence, error_bool). Ties grouped together."""
    bins = defaultdict(lambda: [0, 0])
    for conf, err in items:
        bins[conf][0] += 1
        bins[conf][1] += int(err)
    total_n = sum(v[0] for v in bins.values())
    total_err = sum(v[1] for v in bins.values())
    acc = harm = 0
    prev_cov = 0.0
    aurc = 0.0
    for s in sorted(bins, reverse=True):
        n, e = bins[s]
        acc += n
        harm += e
        cov = acc / total_n
        risk = harm / acc
        aurc += (cov - prev_cov) * risk
        prev_cov = cov
    # Optimal oracle AURC: all clean captures accepted first, then erroneous captures
    clean = total_n - total_err
    opt_aurc = 0.0
    if total_n > 0 and total_err > 0:
        # Clean captures give 0 risk up to clean/total_n; remaining points add step risks
        for k in range(1, total_err + 1):
            acc_k = clean + k
            opt_aurc += (1.0 / total_n) * (k / acc_k)
    return aurc, opt_aurc, aurc - opt_aurc, total_err / total_n


def aurc_cluster_inference(pred_rows, orac_rows):
    """Stratified cluster bootstrap of AURC, E-AURC, random-AURC gap, and oracle gap."""
    def extract_id_pairs(rows):
        by_type = defaultdict(list)
        for row in rows:
            pairs = []
            for m in ("scan", "photo"):
                err = any(judge(row[m]["predictions"][f], sp)[0] != "correct" for f, sp in row["fields"].items())
                pairs.append((row[m]["confidence"], err))
            by_type[row["document_type"]].append(pairs)
        return by_type

    p_strata = extract_id_pairs(pred_rows)
    o_strata = extract_id_pairs(orac_rows)
    p_items = [it for grp in p_strata.values() for pair in grp for it in pair]
    o_items = [it for grp in o_strata.values() for pair in grp for it in pair]

    p_aurc, p_opt, p_eaurc, p_rand = compute_aurc_from_pairs(p_items)
    o_aurc, o_opt, o_eaurc, o_rand = compute_aurc_from_pairs(o_items)

    rng = np.random.default_rng(20261208)
    B = 4000
    diffs_rand = []
    diffs_orac = []
    p_boots = []
    for _ in range(B):
        bp = []
        bo = []
        for h in sorted(p_strata):
            idx = rng.integers(len(p_strata[h]), size=len(p_strata[h]))
            for j in idx:
                bp.extend(p_strata[h][j])
                bo.extend(o_strata[h][j])
        ap, _, _, rp = compute_aurc_from_pairs(bp)
        ao, _, _, _ = compute_aurc_from_pairs(bo)
        p_boots.append(ap)
        diffs_rand.append(rp - ap)
        diffs_orac.append(ao - ap)

    return {
        "predicted": {
            "aurc": p_aurc, "optimal_aurc": p_opt, "e_aurc": p_eaurc, "random_aurc": p_rand,
            "aurc_cluster_95": [float(np.percentile(p_boots, 2.5)), float(np.percentile(p_boots, 97.5))],
            "random_minus_aurc": p_rand - p_aurc,
            "random_minus_aurc_95": [float(np.percentile(diffs_rand, 2.5)), float(np.percentile(diffs_rand, 97.5))],
            "prob_aurc_beats_random": float(np.mean(np.asarray(diffs_rand) > 0)),
        },
        "oracle": {
            "aurc": o_aurc, "optimal_aurc": o_opt, "e_aurc": o_eaurc, "random_aurc": o_rand,
        },
        "oracle_minus_predicted_aurc": o_aurc - p_aurc,
        "oracle_minus_predicted_aurc_95": [float(np.percentile(diffs_orac, 2.5)), float(np.percentile(diffs_orac, 97.5))],
    }


def mcnemar_power_clamped(n, forward, reverse):
    discordance = forward + reverse
    if discordance <= 0:
        return 0.0
    d = np.arange(n + 1)
    critical = binom.ppf(0.025, d, 0.5).astype(int)
    critical -= binom.cdf(critical, d, 0.5) > 0.025
    q = forward / discordance
    reject = binom.cdf(critical, d, q) + binom.sf(d - critical - 1, d, q)
    val = float(binom.pmf(d, n, discordance) @ reject)
    return min(1.0, max(0.0, val))


def bayesian_mcnemar_assurance(n, f_obs_k, r_obs_k, n_pilot, draws=500, seed=20261208):
    """Integrate unconditional McNemar power over independent Jeffreys/Bayes Beta(k+0.5, n-k+0.5)
    posterior approximations for pilot discordance probabilities (clipped so f+r <= 1).
    """
    rng = np.random.default_rng(seed)
    f_post = rng.beta(f_obs_k + 0.5, n_pilot - f_obs_k + 0.5, size=draws)
    r_post = rng.beta(r_obs_k + 0.5, n_pilot - r_obs_k + 0.5, size=draws)
    # Keep valid simplex f + r <= 1
    mask = (f_post + r_post) <= 0.99
    f_post, r_post = f_post[mask], r_post[mask]
    powers = [mcnemar_power_clamped(n, float(f), float(r)) for f, r in zip(f_post, r_post)]
    return float(np.mean(powers))


def run_correction():
    records = [json.loads(l) for l in DEV_MANIFEST.read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    pred_rows, _, _, _ = score_mode_rows(records, DEV_RUN, "predicted", "combined_domain")
    orac_rows, _, _, _ = score_mode_rows(records, DEV_RUN, "oracle", "combined_domain")

    # 1. ID-level paired outcomes (N = 30 independent clusters)
    n00 = n01 = n10 = n11 = 0  # (scan_err, photo_err)
    id_oracle_imp = id_oracle_deg = 0
    for pr, orw in zip(pred_rows, orac_rows):
        s_err = any(judge(pr["scan"]["predictions"][f], sp)[0] != "correct" for f, sp in pr["fields"].items())
        p_err = any(judge(pr["photo"]["predictions"][f], sp)[0] != "correct" for f, sp in pr["fields"].items())
        if not s_err and not p_err:
            n00 += 1
        elif not s_err and p_err:
            n01 += 1
        elif s_err and not p_err:
            n10 += 1
        else:
            n11 += 1
        # Compare ID-level full correctness between predicted and oracle
        p_all_ok = (not s_err) and (not p_err)
        o_s_err = any(judge(orw["scan"]["predictions"][f], sp)[0] != "correct" for f, sp in orw["fields"].items())
        o_p_err = any(judge(orw["photo"]["predictions"][f], sp)[0] != "correct" for f, sp in orw["fields"].items())
        o_all_ok = (not o_s_err) and (not o_p_err)
        id_oracle_imp += int(o_all_ok and not p_all_ok)
        id_oracle_deg += int(p_all_ok and not o_all_ok)

    N = len(pred_rows)
    exact_mcnemar_p = float(binomtest(n01, n01 + n10, 0.5).pvalue) if (n01 + n10) > 0 else 1.0
    oracle_mcnemar_p = float(binomtest(id_oracle_imp, id_oracle_imp + id_oracle_deg, 0.5).pvalue) if (id_oracle_imp + id_oracle_deg) > 0 else 1.0

    # Per-modality independent ID-level accuracy & gate rates (N = 30 each)
    per_modality_id = {}
    for mod in ("scan", "photo"):
        doc_ok = sum(all(judge(r[mod]["predictions"][f], sp)[0] == "correct" for f, sp in r["fields"].items()) for r in pred_rows)
        per_modality_id[mod] = {
            "doc_all_critical_correct": {"k": doc_ok, "n": N, "rate": doc_ok / N, "exact_95": exact_clopper_pearson(doc_ok, N)},
        }

    # ID-level harmful-pass prevalence by gate (at least 1 erroneous accepted capture of ID)
    id_gate_harm = {}
    for g in ("quality", "confidence", "schema", "combined"):
        harm_ids = 0
        acc_ids = 0
        for row in pred_rows:
            has_acc = False
            has_harm = False
            for m in ("scan", "photo"):
                acc = row[m]["gates"][g]
                err = any(judge(row[m]["predictions"][f], sp)[0] != "correct" for f, sp in row["fields"].items())
                has_acc |= bool(acc)
                has_harm |= bool(acc and err)
            acc_ids += int(has_acc)
            harm_ids += int(has_harm)
        id_gate_harm[g] = {
            "ids_with_accepted_capture": acc_ids,
            "ids_with_harmful_accepted_capture": harm_ids,
            "id_harmful_pass_prevalence": harm_ids / N,
            "exact_95": exact_clopper_pearson(harm_ids, N),
            "wilson_95": wilson_ci(harm_ids, N),
        }

    # 2. Capture-level cluster DEFF & corrected CIs (M=60 captures across N=30 IDs)
    capture_clustered = {
        "capture_any_field_error": cluster_deff_and_ci(
            pred_rows, lambda r, m: any(judge(r[m]["predictions"][f], sp)[0] != "correct" for f, sp in r["fields"].items())
        ),
        "quality_accepted": cluster_deff_and_ci(pred_rows, lambda r, m: r[m]["gates"]["quality"]),
        "confidence_accepted": cluster_deff_and_ci(pred_rows, lambda r, m: r[m]["gates"]["confidence"]),
        "schema_accepted": cluster_deff_and_ci(pred_rows, lambda r, m: r[m]["gates"]["schema"]),
        "combined_accepted": cluster_deff_and_ci(pred_rows, lambda r, m: r[m]["gates"]["combined"]),
        "schema_harmful_capture": cluster_deff_and_ci(
            pred_rows, lambda r, m: r[m]["gates"]["schema"] and any(judge(r[m]["predictions"][f], sp)[0] != "correct" for f, sp in r["fields"].items())
        ),
        "confidence_harmful_capture": cluster_deff_and_ci(
            pred_rows, lambda r, m: r[m]["gates"]["confidence"] and any(judge(r[m]["predictions"][f], sp)[0] != "correct" for f, sp in r["fields"].items())
        ),
    }

    # 3. Stratified cluster ratio inference for photo - scan
    paired_field_ci = stratified_cluster_ratio_ci(pred_rows)
    oracle_paired_field_ci = stratified_cluster_ratio_ci(orac_rows)

    # 4. AURC cluster inference
    aurc_stats = aurc_cluster_inference(pred_rows, orac_rows)

    # 5. Corrected confirmatory sizing on max 778 untouched IDs
    sizing_power_grid = []
    for n in (200, 300, 384, 500, 600, 778):
        sizing_power_grid.append({
            "ids": n,
            "mcnemar_power_scenarios": {
                "conservative_0.08_vs_0.02": mcnemar_power_clamped(n, 0.08, 0.02),
                "moderate_0.10_vs_0.02": mcnemar_power_clamped(n, 0.10, 0.02),
                "moderate_0.12_vs_0.04": mcnemar_power_clamped(n, 0.12, 0.04),
                "observed_point_0.167_vs_0.0": mcnemar_power_clamped(n, n01 / N, n10 / N),
            },
            "bayesian_predictive_assurance_from_pilot_5_0": bayesian_mcnemar_assurance(n, n01, n10, N),
            "id_harmful_pass_expected_95_wilson_width_pp": {
                "p_0.01": 100.0 * expected_wilson_width(n, 0.01),
                "p_0.02": 100.0 * expected_wilson_width(n, 0.02),
                "p_0.033_schema_id_obs": 100.0 * expected_wilson_width(n, 1 / 30),
                "p_0.067_conf_id_obs": 100.0 * expected_wilson_width(n, 2 / 30),
            },
        })

    return {
        "scope": "G13.11-B corrected statistical inference on independent 30-ID (60-capture) dev panel",
        "id_level_independent": {
            "N": N,
            "scan_err_photo_err_table": {"n00_both_ok": n00, "n01_scan_ok_photo_err": n01, "n10_scan_err_photo_ok": n10, "n11_both_err": n11},
            "photo_minus_scan_id_error_rate": (n01 - n10) / N,
            "newcombe_paired_95_ci": newcombe_paired_ci(n00, n01, n10, n11),
            "exact_two_sided_mcnemar_p": exact_mcnemar_p,
            "per_modality": per_modality_id,
            "id_harmful_pass_prevalence_by_gate": id_gate_harm,
            "oracle_vs_predicted_id_transitions": {
                "oracle_improved_ids": id_oracle_imp,
                "oracle_degraded_ids": id_oracle_deg,
                "exact_mcnemar_p": oracle_mcnemar_p,
            },
        },
        "capture_level_cluster_adjusted": capture_clustered,
        "paired_field_accuracy_photo_minus_scan": {
            "predicted_combined_domain": paired_field_ci,
            "oracle_combined_domain": oracle_paired_field_ci,
        },
        "aurc_selective_risk": aurc_stats,
        "confirmatory_sizing_corrected_max_778": sizing_power_grid,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(run_correction(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
