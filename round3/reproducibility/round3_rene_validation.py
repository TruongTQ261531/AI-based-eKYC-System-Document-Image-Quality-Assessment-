#!/usr/bin/env python3
"""
Gemini Deep Research Round 3 — Self-Contained Real-Data Validation & Experiments
EASE 2027 RENE: "Testing OCR Replacements on Identity Documents: Admission Errors and Fixed-Budget Review"

Strictly ingests the 5 verified CSV files from user_uploaded_files/ and produces:
  - round3_results.json (complete quantitative output with provenance tags)
  - round3_summary_tables.csv (tidy flat summary for verification/handoff)
  - stdout execution log

Provenance tags used:
  - REAL-DATA RECOMPUTED (row-level)
  - AGGREGATE RECOMPUTED
  - SIMULATION
  - PAPER/REPOSITORY-REPORTED
  - NOT EXECUTED/BLOCKED
"""

from __future__ import annotations
import json
import math
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(
    os.environ.get(
        "RENE_DATA_DIR",
        "inputs",
    )
)
OUT_DIR = Path(
    os.environ.get(
        "RENE_OUT_DIR",
        "outputs",
    )
)
OUT_DIR.mkdir(parents=True, exist_ok=True)


def round_half_even(x: float) -> int:
    return int(np.rint(x))


def budget_20pct(n: int) -> int:
    return max(1, round_half_even(0.20 * n))


def expected_inclusion_weights(scores: np.ndarray, k: int) -> np.ndarray:
    """Exact uniform tie-averaging top-k inclusion weights."""
    n = len(scores)
    if n == 0 or k <= 0:
        return np.zeros(n, dtype=np.float64)
    if k >= n:
        return np.ones(n, dtype=np.float64)
    order = np.argsort(-scores, kind="mergesort")
    sorted_s = scores[order]
    cutoff = sorted_s[k - 1]
    strictly_above = scores > cutoff
    at_cutoff = scores == cutoff
    n_above = int(strictly_above.sum())
    n_tie = int(at_cutoff.sum())
    rem = k - n_above
    w = np.zeros(n, dtype=np.float64)
    w[strictly_above] = 1.0
    if n_tie > 0 and rem > 0:
        w[at_cutoff] = rem / float(n_tie)
    return w


def expected_ap_uniform_ties(scores: np.ndarray, y: np.ndarray) -> float:
    """Exact expected Average Precision under uniform random permutations within tie blocks."""
    y = np.asarray(y, dtype=np.float64)
    total_pos = y.sum()
    if total_pos <= 0:
        return float("nan")
    scores = np.asarray(scores, dtype=np.float64)
    # Sort descending by score; group identical scores
    uniq = np.sort(np.unique(scores))[::-1]
    cum_pos = 0.0
    cum_n = 0
    ap_sum = 0.0
    for u in uniq:
        mask = scores == u
        m = int(mask.sum())
        p = float(y[mask].sum())
        if p > 0:
            # Expected precision at rank cum_n + j (j=1..m) conditional on a positive at rank cum_n + j
            # Other m-1 positions contain p-1 positives uniformly distributed
            for j in range(1, m + 1):
                exp_pos_before = cum_pos + ((j - 1) * (p - 1) / (m - 1) if m > 1 else 0.0)
                exp_prec = (exp_pos_before + 1.0) / float(cum_n + j)
                ap_sum += (p / float(m)) * exp_prec
        cum_pos += p
        cum_n += m
    return float(ap_sum / total_pos)


def auroc_half_tie(scores: np.ndarray, y: np.ndarray) -> float:
    y = np.asarray(y, dtype=np.int64)
    scores = np.asarray(scores, dtype=np.float64)
    pos = y == 1
    neg = y == 0
    n_pos = int(pos.sum())
    n_neg = int(neg.sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = stats.rankdata(scores, method="average")
    u = ranks[pos].sum() - n_pos * (n_pos + 1) / 2.0
    return float(u / (n_pos * n_neg))


def sign_tail_p(diffs: np.ndarray) -> float:
    """Phipson-Smyth approximate two-sided sign-tail summary."""
    valid = diffs[np.isfinite(diffs)]
    b = len(valid)
    if b == 0:
        return float("nan")
    n_neg = int((valid < 0).sum())
    n_pos = int((valid > 0).sum())
    return float(min(1.0, 2.0 * (1 + min(n_neg, n_pos)) / (b + 1.0)))


def obuchowski_paired_roc_diff(
    y: np.ndarray, conf: np.ndarray, t4: np.ndarray, clusters: np.ndarray
) -> dict:
    """
    Obuchowski (1997, Biometrics 53:567-578) clustered placement-value variance
    for paired AUROC difference (T4 minus Conf).
    """
    y = np.asarray(y, dtype=np.int64)
    conf = np.asarray(conf, dtype=np.float64)
    t4 = np.asarray(t4, dtype=np.float64)
    clusters = np.asarray(clusters)

    pos_idx = np.where(y == 1)[0]
    neg_idx = np.where(y == 0)[0]
    n_pos = len(pos_idx)
    n_neg = len(neg_idx)
    if n_pos == 0 or n_neg == 0:
        return {"error": "single_class"}

    # Placement matrices (n_pos x n_neg): I(s_pos > s_neg) + 0.5 I(s_pos == s_neg)
    t4_p = t4[pos_idx][:, None]
    t4_n = t4[neg_idx][None, :]
    c_p = conf[pos_idx][:, None]
    c_n = conf[neg_idx][None, :]

    m_t4 = (t4_p > t4_n).astype(np.float64) + 0.5 * (t4_p == t4_n).astype(np.float64)
    m_c = (c_p > c_n).astype(np.float64) + 0.5 * (c_p == c_n).astype(np.float64)
    d_mat = m_t4 - m_c

    theta_diff = float(d_mat.mean())
    row_means = d_mat.mean(axis=1) - theta_diff  # for correct (pos)
    col_means = d_mat.mean(axis=0) - theta_diff  # for error (neg)

    uniq_c = np.unique(clusters)
    g = len(uniq_c)
    c_pos = clusters[pos_idx]
    c_neg = clusters[neg_idx]

    u_i = np.zeros(g, dtype=np.float64)
    v_i = np.zeros(g, dtype=np.float64)
    for idx, cl in enumerate(uniq_c):
        pm = c_pos == cl
        nm = c_neg == cl
        if pm.any():
            u_i[idx] = row_means[pm].sum() / float(n_pos)
        if nm.any():
            v_i[idx] = col_means[nm].sum() / float(n_neg)

    g_pos = int((u_i != 0).sum())
    g_neg = int((v_i != 0).sum())
    # Exact paper S40 formula: (m_pos/(m_pos-1))*sum(u^2) + (m_neg/(m_neg-1))*sum(v^2) + 2*(G/(G-1))*sum(u*v)
    m_pos = len(np.unique(c_pos))
    m_neg = len(np.unique(c_neg))
    var_pos = (m_pos / (m_pos - 1.0)) * float(np.sum(u_i ** 2)) if m_pos > 1 else 0.0
    var_neg = (m_neg / (m_neg - 1.0)) * float(np.sum(v_i ** 2)) if m_neg > 1 else 0.0
    cov_pn = (g / (g - 1.0)) * float(np.sum(u_i * v_i)) if g > 1 else 0.0
    var_total = max(0.0, var_pos + var_neg + 2.0 * cov_pn)
    se = math.sqrt(var_total)
    stat = theta_diff / se if se > 0 else float("nan")
    df_err = max(1, m_neg - 1)
    p_t = float(2.0 * stats.t.sf(abs(stat), df=df_err)) if math.isfinite(stat) else float("nan")
    p_z = float(2.0 * stats.norm.sf(abs(stat))) if math.isfinite(stat) else float("nan")
    return {
        "auroc_t4": float(m_t4.mean()),
        "auroc_conf": float(m_c.mean()),
        "diff_pp": float(theta_diff * 100.0),
        "se_pp": float(se * 100.0),
        "stat": float(stat),
        "df_error_clusters": int(df_err),
        "m_pos_clusters": int(m_pos),
        "m_neg_clusters": int(m_neg),
        "G_total": int(g),
        "raw_p_t": p_t,
        "raw_p_z": p_z,
        "var_pos": var_pos,
        "var_neg": var_neg,
        "cross_cov": cov_pn,
    }


def eval_docxpand_pair(df: pd.DataFrame, old: str, new: str, fixed_k: int | None = None,
                       col_dis: str | None = None, width: str = "w320") -> dict:
    """Evaluate all ranking methods on a directed DocXPand disagreement queue."""
    if col_dis is None:
        # Handle symmetric columns in 03 CSV
        if (old, new) == ("small", "medium") or (old, new) == ("medium", "small"):
            col_dis = f"small_to_medium_disagree_{width}"
        elif (old, new) == ("v4", "v5"):
            col_dis = f"v4_to_v5_disagree_{width}"
        elif (old, new) == ("v5", "small"):
            col_dis = f"v5_to_small_disagree_{width}"
        elif (old, new) == ("v5", "medium"):
            col_dis = f"v5_to_medium_disagree_{width}"
        else:
            raise ValueError(f"Unknown pair {old}->{new}")

    q = df[df[col_dis] == 1].copy()
    Q = len(q)
    old_ok = q[f"{old}_correct_{width}"].to_numpy(dtype=np.int64)
    new_ok = q[f"{new}_correct_{width}"].to_numpy(dtype=np.int64)
    is_reg = (old_ok == 1) & (new_ok == 0)
    is_rec = (old_ok == 0) & (new_ok == 1)
    is_dbl = (old_ok == 0) & (new_ok == 0)
    R = int(is_reg.sum())
    F = int(is_rec.sum())
    D = int(is_dbl.sum())
    k = fixed_k if fixed_k is not None else budget_20pct(Q)

    c_old = q[f"{old}_confidence_{width}"].to_numpy(dtype=np.float64)
    c_new = q[f"{new}_confidence_{width}"].to_numpy(dtype=np.float64)
    t4_old = q[f"{old}_t4_{width}"].to_numpy(dtype=np.float64)
    t4_new = q[f"{new}_t4_{width}"].to_numpy(dtype=np.float64)
    ent_old = q[f"{old}_entropy"].to_numpy(dtype=np.float64)
    gini_old = q[f"{old}_gini"].to_numpy(dtype=np.float64)
    ord_id = q["field_ordinal"].to_numpy(dtype=np.int64)

    base_scores = {
        "OldConf": c_old,
        "LowEnt": -ent_old,
        "LowGini": -gini_old,
        "J_CONF": c_old * (1.0 - c_new),
        "Drop": c_old - c_new,
        "OldT4": t4_old,
        "JointT4": t4_old * (1.0 - t4_new),
    }

    # Gate50: keep top ceil(Q/2) by OldConf (deterministic tie-break by field_ordinal asc), then JointT4
    n_g = math.ceil(Q / 2.0)
    g_ord = np.lexsort((ord_id, -c_old))
    g_keep = np.zeros(Q, dtype=bool)
    g_keep[g_ord[:n_g]] = True
    g_drop_reg = int((~g_keep & is_reg).sum())

    # S19c: keep top 2*k by OldConf INCLUDING all boundary ties, then JointT4
    s19_limit = min(Q, 2 * k)
    if s19_limit >= Q:
        s19_keep = np.ones(Q, dtype=bool)
    else:
        sorted_c = np.sort(c_old)[::-1]
        s19_thr = sorted_c[s19_limit - 1]
        s19_keep = c_old >= s19_thr
    s19_drop_reg = int((~s19_keep & is_reg).sum())

    jt4 = base_scores["JointT4"]
    results = {
        "Q": Q, "R": R, "F": F, "D": D, "k": k,
        "Gate50_kept": int(g_keep.sum()), "Gate50_dropped_R": g_drop_reg,
        "Gate50_calls_ceiling": int(g_keep.sum()) * 26,
        "S19c_kept": int(s19_keep.sum()), "S19c_dropped_R": s19_drop_reg,
        "S19c_calls_ceiling": int(s19_keep.sum()) * 26,
        "Full_calls_ceiling": Q * 26,
        "methods": {},
    }

    hit_vectors = {}
    for name, s in base_scores.items():
        w = expected_inclusion_weights(s, k)
        r_hits = float((w * is_reg).sum())
        f_slots = float((w * is_rec).sum())
        d_slots = float((w * is_dbl).sum())
        ap = expected_ap_uniform_ties(s, is_reg)
        results["methods"][name] = {
            "hits": r_hits,
            "recall_pp": float(100.0 * r_hits / R) if R > 0 else float("nan"),
            "precision_pp": float(100.0 * r_hits / k) if k > 0 else float("nan"),
            "F_slots": f_slots,
            "D_slots": d_slots,
            "AP": ap,
            "split_tie": bool(np.any((w > 0) & (w < 1))),
        }
        hit_vectors[name] = w

    for name, keep, drop_r in [
        ("Gate50", g_keep, g_drop_reg),
        ("S19c", s19_keep, s19_drop_reg),
    ]:
        sub_idx = np.where(keep)[0]
        w_sub = expected_inclusion_weights(jt4[sub_idx], k)
        w = np.zeros(Q, dtype=np.float64)
        w[sub_idx] = w_sub
        r_hits = float((w * is_reg).sum())
        f_slots = float((w * is_rec).sum())
        d_slots = float((w * is_dbl).sum())
        results["methods"][name] = {
            "hits": r_hits,
            "recall_pp": float(100.0 * r_hits / R) if R > 0 else float("nan"),
            "precision_pp": float(100.0 * r_hits / k) if k > 0 else float("nan"),
            "F_slots": f_slots,
            "D_slots": d_slots,
            "dropped_R": drop_r,
            "kept": int(keep.sum()),
            "calls_ceiling": int(keep.sum()) * 26,
            "split_tie": bool(np.any((w > 0) & (w < 1))),
        }
        hit_vectors[name] = w

    # Exact overlaps vs OldConf
    def overlap(w_a, w_b):
        # Expected overlap under independent uniform tie draws if split; exact if integer
        both = float(np.sum(w_a * w_b * is_reg))
        a_only = float(np.sum(w_a * (1.0 - w_b) * is_reg))
        b_only = float(np.sum((1.0 - w_a) * w_b * is_reg))
        neither = float(np.sum((1.0 - w_a) * (1.0 - w_b) * is_reg))
        return {"both": both, "A_only": a_only, "B_only": b_only, "neither": neither}

    results["overlap_OldConf_vs_JointT4"] = overlap(hit_vectors["OldConf"], hit_vectors["JointT4"])
    results["overlap_OldConf_vs_Gate50"] = overlap(hit_vectors["OldConf"], hit_vectors["Gate50"])
    results["overlap_Gate50_vs_S19c"] = overlap(hit_vectors["Gate50"], hit_vectors["S19c"])
    return results


def fast_whole_cluster_bootstrap_doc(
    df: pd.DataFrame,
    old: str,
    new: str,
    B: int = 10000,
    seed: int = 20270301,
    fixed_k: int | None = None,
    width: str = "w320",
) -> dict:
    """
    Fast paired whole-scene bootstrap (resampling ALL scenes including zero-disagreement scenes
    with exact multiplicity) for DocXPand OldConf, JointT4, Gate50, and S19c.
    """
    col_dis = f"small_to_medium_disagree_{width}" if {old, new} == {"small", "medium"} else f"{old}_to_{new}_disagree_{width}"
    scenes = df["scene_group"].to_numpy()
    uniq_scenes = np.unique(scenes)
    M = len(uniq_scenes)
    scene_to_idx = {s: i for i, s in enumerate(uniq_scenes)}
    s_idx = np.array([scene_to_idx[s] for s in scenes], dtype=np.int64)

    dis_mask = (df[col_dis].to_numpy(dtype=np.int64) == 1)
    q_sidx = s_idx[dis_mask]
    q_df = df.loc[dis_mask]
    old_ok = q_df[f"{old}_correct_{width}"].to_numpy(dtype=np.int64)
    new_ok = q_df[f"{new}_correct_{width}"].to_numpy(dtype=np.int64)
    is_reg = ((old_ok == 1) & (new_ok == 0)).astype(np.float64)
    c_old = q_df[f"{old}_confidence_{width}"].to_numpy(dtype=np.float64)
    t4_old = q_df[f"{old}_t4_{width}"].to_numpy(dtype=np.float64)
    t4_new = q_df[f"{new}_t4_{width}"].to_numpy(dtype=np.float64)
    jt4 = t4_old * (1.0 - t4_new)
    ord_id = q_df["field_ordinal"].to_numpy(dtype=np.int64)

    # Pre-sort indices for speed
    ord_c = np.lexsort((ord_id, -c_old))
    ord_j = np.lexsort((ord_id, -jt4))
    c_sorted = c_old[ord_c]
    j_sorted = jt4[ord_j]
    reg_c = is_reg[ord_c]
    reg_j = is_reg[ord_j]
    sidx_c = q_sidx[ord_c]
    sidx_j = q_sidx[ord_j]

    def topk_weighted_hits(sorted_scores, sorted_reg, mult, k):
        cum = np.cumsum(mult)
        pos = int(np.searchsorted(cum, k, side="left"))
        if pos >= len(sorted_scores):
            return float(np.sum(mult * sorted_reg))
        thr = sorted_scores[pos]
        above = sorted_scores > thr
        tie = sorted_scores == thr
        m_above = float(mult[above].sum())
        m_tie = float(mult[tie].sum())
        rem = k - m_above
        hits = float(np.sum(mult[above] * sorted_reg[above]))
        if m_tie > 0 and rem > 0:
            hits += (rem / m_tie) * float(np.sum(mult[tie] * sorted_reg[tie]))
        return hits

    rng = np.random.default_rng(seed)
    diffs_c_minus_j = np.empty(B, dtype=np.float64)
    diffs_g_minus_c = np.empty(B, dtype=np.float64)
    diffs_g_minus_j = np.empty(B, dtype=np.float64)
    diffs_g_minus_s19 = np.empty(B, dtype=np.float64)
    zero_event = 0
    underfill = 0
    valid = 0

    for b in range(B):
        draw = rng.integers(0, M, size=M)
        counts = np.bincount(draw, minlength=M).astype(np.float64)
        mult_c = counts[sidx_c]
        Q_b = int(mult_c.sum())
        R_b = float(np.sum(mult_c * reg_c))
        if R_b <= 0:
            zero_event += 1
            diffs_c_minus_j[b] = np.nan
            diffs_g_minus_c[b] = np.nan
            diffs_g_minus_j[b] = np.nan
            diffs_g_minus_s19[b] = np.nan
            continue
        k_b = fixed_k if fixed_k is not None else budget_20pct(Q_b)
        if Q_b < k_b:
            underfill += 1
            k_eff = Q_b
        else:
            k_eff = k_b

        hits_c = topk_weighted_hits(c_sorted, reg_c, mult_c, k_eff)
        mult_j = counts[sidx_j]
        hits_j = topk_weighted_hits(j_sorted, reg_j, mult_j, k_eff)

        # Gate50: keep first ceil(Q_b/2) in ord_c order (deterministic tie break by field_ordinal)
        n_g = math.ceil(Q_b / 2.0)
        cum_c = np.cumsum(mult_c)
        g_mult = np.zeros_like(mult_c)
        idx_g = int(np.searchsorted(cum_c, n_g, side="left"))
        if idx_g > 0:
            g_mult[:idx_g] = mult_c[:idx_g]
        if idx_g < len(mult_c):
            prev = cum_c[idx_g - 1] if idx_g > 0 else 0.0
            g_mult[idx_g] = min(mult_c[idx_g], max(0.0, n_g - prev))
        # Map g_mult back to original q order then sort by ord_j
        active_g = g_mult > 0
        g_scores = jt4[ord_c[active_g]]
        g_reg = reg_c[active_g]
        g_m = g_mult[active_g]
        g_ord = np.argsort(-g_scores, kind="mergesort")
        hits_g = topk_weighted_hits(g_scores[g_ord], g_reg[g_ord], g_m[g_ord], k_eff)

        # S19c: keep first 2*k_eff including all ties on c_old
        lim = min(Q_b, 2 * k_eff)
        idx_s = int(np.searchsorted(cum_c, lim, side="left"))
        if idx_s >= len(c_sorted):
            s19_active = mult_c > 0
        else:
            thr_s = c_sorted[idx_s]
            s19_active = (c_sorted >= thr_s) & (mult_c > 0)
        s_scores = jt4[ord_c[s19_active]]
        s_reg = reg_c[s19_active]
        s_m = mult_c[s19_active]
        s_ord = np.argsort(-s_scores, kind="mergesort")
        hits_s19 = topk_weighted_hits(s_scores[s_ord], s_reg[s_ord], s_m[s_ord], k_eff)

        scale = 100.0 / R_b
        diffs_c_minus_j[b] = (hits_c - hits_j) * scale
        diffs_g_minus_c[b] = (hits_g - hits_c) * scale
        diffs_g_minus_j[b] = (hits_g - hits_j) * scale
        diffs_g_minus_s19[b] = (hits_g - hits_s19) * scale
        valid += 1

    def summarize(arr):
        v = arr[np.isfinite(arr)]
        lo, hi = np.percentile(v, [2.5, 97.5])
        return {
            "mean_pp": float(np.mean(v)),
            "lo_pp": float(lo),
            "hi_pp": float(hi),
            "sign_tail_p": sign_tail_p(v),
            "valid": int(len(v)),
        }

    return {
        "M_scenes": int(M),
        "B": int(B),
        "seed": int(seed),
        "fixed_k": fixed_k,
        "valid_draws": int(valid),
        "zero_event_draws": int(zero_event),
        "underfill_draws": int(underfill),
        "OldConf_minus_JointT4": summarize(diffs_c_minus_j),
        "Gate50_minus_OldConf": summarize(diffs_g_minus_c),
        "Gate50_minus_JointT4": summarize(diffs_g_minus_j),
        "Gate50_minus_S19c": summarize(diffs_g_minus_s19),
    }


def eval_factorial_cell(df4: pd.DataFrame, cond: str, old: str, new: str) -> dict:
    sub = df4[df4["condition"] == cond].copy()
    dis_col = f"{old}_to_{new}_disagree"
    reg_col = f"{old}_to_{new}_regression"
    rec_col = f"{old}_to_{new}_recovery"
    dbl_col = f"{old}_to_{new}_double_failure"

    q = sub[sub[dis_col] == 1].copy()
    Q = len(q)
    is_reg = q[reg_col].to_numpy(dtype=np.int64)
    is_rec = q[rec_col].to_numpy(dtype=np.int64)
    is_dbl = q[dbl_col].to_numpy(dtype=np.int64)
    R = int(is_reg.sum())
    F = int(is_rec.sum())
    D = int(is_dbl.sum())
    event_ids = int(q.loc[q[reg_col] == 1, "id_group"].nunique())
    k = budget_20pct(Q)

    c_old = q[f"{old}_conf"].to_numpy(dtype=np.float64)
    c_new = q[f"{new}_conf"].to_numpy(dtype=np.float64)
    ent_old = q[f"{old}_entropy"].to_numpy(dtype=np.float64)
    t2_old = q[f"{old}_t2"].to_numpy(dtype=np.float64)
    t2_new = q[f"{new}_t2"].to_numpy(dtype=np.float64)
    t4_old = q[f"{old}_t4"].to_numpy(dtype=np.float64)
    t4_new = q[f"{new}_t4"].to_numpy(dtype=np.float64)
    calls_extra = (
        q[f"{old}_ocr_calls_extra"].to_numpy(dtype=np.int64)
        + q[f"{new}_ocr_calls_extra"].to_numpy(dtype=np.int64)
    )
    ord_id = q["field_ordinal"].to_numpy(dtype=np.int64)

    jt4 = t4_old * (1.0 - t4_new)
    methods_s = {
        "OldConf": c_old,
        "LowEnt": -ent_old,
        "ConfDrop": c_old - c_new,
        "J_CONF": c_old * (1.0 - c_new),
        "JointT2": t2_old * (1.0 - t2_new),
        "JointT4": jt4,
    }
    res = {
        "condition": cond, "pair": f"{old}_to_{new}",
        "Q": Q, "R": R, "F": F, "D": D, "event_ids": event_ids,
        "sparse_lt10": event_ids < 10, "k20": k,
        "logged_calls_full": int(calls_extra.sum()),
        "ceiling_calls_full": Q * 26,
        "methods": {},
    }
    for name, s in methods_s.items():
        w = expected_inclusion_weights(s, k)
        hits = float((w * is_reg).sum())
        res["methods"][name] = {
            "hits": hits,
            "recall_pp": float(100.0 * hits / R) if R > 0 else float("nan"),
            "precision_pp": float(100.0 * hits / k) if k > 0 else float("nan"),
            "AP": expected_ap_uniform_ties(s, is_reg),
            "F_slots": float((w * is_rec).sum()),
            "D_slots": float((w * is_dbl).sum()),
        }

    # Gate50
    n_g = math.ceil(Q / 2.0)
    g_ord = np.lexsort((ord_id, -c_old))
    g_keep = np.zeros(Q, dtype=bool)
    g_keep[g_ord[:n_g]] = True
    w_g = np.zeros(Q, dtype=np.float64)
    w_g[g_keep] = expected_inclusion_weights(jt4[g_keep], k)
    res["methods"]["Gate50"] = {
        "hits": float((w_g * is_reg).sum()),
        "recall_pp": float(100.0 * (w_g * is_reg).sum() / R) if R > 0 else float("nan"),
        "kept": int(g_keep.sum()),
        "dropped_R": int((~g_keep & (is_reg == 1)).sum()),
        "logged_calls": int(calls_extra[g_keep].sum()),
        "ceiling_calls": int(g_keep.sum()) * 26,
    }

    # S19c
    lim = min(Q, 2 * k)
    if lim >= Q:
        s19_keep = np.ones(Q, dtype=bool)
    else:
        thr = np.sort(c_old)[::-1][lim - 1]
        s19_keep = c_old >= thr
    w_s = np.zeros(Q, dtype=np.float64)
    w_s[s19_keep] = expected_inclusion_weights(jt4[s19_keep], k)
    res["methods"]["S19c"] = {
        "hits": float((w_s * is_reg).sum()),
        "recall_pp": float(100.0 * (w_s * is_reg).sum() / R) if R > 0 else float("nan"),
        "kept": int(s19_keep.sum()),
        "dropped_R": int((~s19_keep & (is_reg == 1)).sum()),
        "logged_calls": int(calls_extra[s19_keep].sum()),
        "ceiling_calls": int(s19_keep.sum()) * 26,
    }
    return res


def factorial_2x2_bootstrap(df4: pd.DataFrame, B: int = 10000, seed: int = 20270302) -> dict:
    """Paired 33-ID cluster bootstrap for the 2x2 blur x non-clipping shift factorial."""
    ids = np.sort(df4["id_group"].unique())
    G = len(ids)
    # Build per-ID condition averages for exact acc, CER, S->M reg, v5->M reg, S->M Q
    conds = ["C00", "C01", "C10", "C11"]
    metrics = {}
    for mcol in ["small_ok", "medium_ok", "v5_ok", "small_cer", "medium_cer", "v5_cer",
                 "small_to_medium_regression", "v5_to_medium_regression", "small_to_medium_disagree"]:
        mat = np.zeros((G, 4), dtype=np.float64)
        for ci, c in enumerate(conds):
            sub = df4[df4["condition"] == c]
            grp = sub.groupby("id_group")[mcol].mean().reindex(ids).to_numpy()
            mat[:, ci] = grp
        metrics[mcol] = mat

    rng = np.random.default_rng(seed)
    idx_mat = rng.integers(0, G, size=(B, G))

    out = {"G_ids": int(G), "B": int(B), "seed": int(seed), "contrasts": {}}
    for mcol, mat in metrics.items():
        scale = 1.0 if "cer" in mcol else 100.0
        obs = mat.mean(axis=0) * scale
        boot = mat[idx_mat].mean(axis=1) * scale  # (B, 4)
        # Main blur = 0.5*((C10-C00)+(C11-C01))
        # Main crop = 0.5*((C01-C00)+(C11-C10))
        # Interaction = (C11-C10)-(C01-C00)
        eff_funcs = {
            "blur_main": lambda x: 0.5 * ((x[..., 2] - x[..., 0]) + (x[..., 3] - x[..., 1])),
            "crop_main": lambda x: 0.5 * ((x[..., 1] - x[..., 0]) + (x[..., 3] - x[..., 2])),
            "interaction": lambda x: (x[..., 3] - x[..., 2]) - (x[..., 1] - x[..., 0]),
        }
        out["contrasts"][mcol] = {"cell_means": {c: float(obs[i]) for i, c in enumerate(conds)}}
        for ename, fn in eff_funcs.items():
            o = float(fn(obs))
            bd = fn(boot)
            lo, hi = np.percentile(bd, [2.5, 97.5])
            out["contrasts"][mcol][ename] = {
                "est": o, "lo": float(lo), "hi": float(hi), "p_sign_tail": sign_tail_p(bd)
            }

    # Wrong-but-stable Medium errors at tau_T4 = 0.405
    ws = {}
    for c in conds:
        sub = df4[df4["condition"] == c]
        err = sub["medium_ok"] == 0
        st = sub["medium_t4"] >= 0.405
        ws[c] = {
            "errors": int(err.sum()),
            "wrong_stable": int((err & st).sum()),
            "pct_of_errors": float(100.0 * (err & st).sum() / err.sum()),
            "corr_stable": int((~err & st).sum()),
            "corr_unstable": int((~err & ~st).sum()),
            "wrong_unstable": int((err & ~st).sum()),
        }
    out["medium_stability_quadrants_tau0405"] = ws
    # Regressions without T4 drop across all 4 conditions (S->M)
    sm_reg = df4[df4["small_to_medium_regression"] == 1]
    out["small_to_medium_total_reg"] = int(len(sm_reg))
    out["small_to_medium_no_t4_drop"] = int((sm_reg["medium_t4"] >= sm_reg["small_t4"]).sum())
    out["small_to_medium_same_len_sub"] = int((sm_reg["small_pred_len"] == sm_reg["medium_pred_len"]).sum())
    return out


def mcnemar_exact_power_curve(R: int = 24, p01_list=(0.05, 0.08, 0.12, 0.16, 0.20),
                              delta_list=(0.10, 0.20, 0.30, 0.40, 0.50)) -> dict:
    """Analytical exact two-sided McNemar power averaging over binomial discordance count."""
    results = {}
    for p01 in p01_list:
        row = {}
        mde80 = None
        for d_int in range(1, 800):
            delta = d_int / 1000.0
            p10 = p01 + delta
            if p01 + p10 > 1.0:
                continue
            p_disc = p01 + p10
            q_prob = p10 / p_disc
            # Exact power averaged over M ~ Bin(R, p_disc)
            pwr = 0.0
            for m in range(1, R + 1):
                pm = stats.binom.pmf(m, R, p_disc)
                # Two-sided exact binomial test p <= 0.05 for k ~ Bin(m, q_prob)
                ks = np.arange(0, m + 1)
                # exact two-sided p-value under H0: p=0.5
                p_vals = np.array([min(1.0, 2.0 * min(stats.binom.cdf(min(k, m - k), m, 0.5), 1.0)) for k in ks])
                rej = p_vals <= 0.05
                if rej.any():
                    pwr += pm * float(stats.binom.pmf(ks[rej], m, q_prob).sum())
            if mde80 is None and pwr >= 0.80:
                mde80 = delta * 100.0
            if round(delta, 3) in delta_list:
                row[f"delta_{int(round(delta*100))}pp"] = float(pwr * 100.0)
        row["mde80_pp"] = mde80
        results[f"p01_{p01:.2f}"] = row
    return results


def eval_mobile_queue(d6: pd.DataFrame, suite: str, old: str, new: str) -> dict:
    sub = d6[d6["suite"] == suite]
    a = sub[sub["reader"] == old].set_index("field_group")
    b = sub[sub["reader"] == new].set_index("field_group")
    common = a.index.intersection(b.index)
    a = a.loc[common]
    b = b.loc[common]
    dis = a["pred_equiv_group_within_field"] != b["pred_equiv_group_within_field"]
    a = a.loc[dis]
    b = b.loc[dis]
    old_ok = a["is_correct"].to_numpy(dtype=np.int64)
    new_ok = b["is_correct"].to_numpy(dtype=np.int64)
    is_reg = ((old_ok == 1) & (new_ok == 0)).astype(np.int64)
    is_rec = ((old_ok == 0) & (new_ok == 1)).astype(np.int64)
    is_dbl = ((old_ok == 0) & (new_ok == 0)).astype(np.int64)
    Q = len(a)
    R = int(is_reg.sum())
    k = budget_20pct(Q)
    scores = {
        "OldConf": a["native_conf"].to_numpy(dtype=np.float64),
        "OldH_T2": a["h_opt_t2"].to_numpy(dtype=np.float64),
        "OldH_T4": a["h_opt_t4"].to_numpy(dtype=np.float64),
        "JointT2": a["h_opt_t2"].to_numpy(dtype=np.float64) * (1.0 - b["h_opt_t2"].to_numpy(dtype=np.float64)),
        "JointT4": a["h_opt_t4"].to_numpy(dtype=np.float64) * (1.0 - b["h_opt_t4"].to_numpy(dtype=np.float64)),
    }
    out = {
        "suite": suite, "pair": f"{old}->{new}",
        "Q": Q, "R": R, "F": int(is_rec.sum()), "D": int(is_dbl.sum()),
        "k20": k,
        "event_clusters": int(a.loc[is_reg == 1, "cluster_group"].nunique()),
        "methods": {},
    }
    for name, s in scores.items():
        w = expected_inclusion_weights(s, k)
        out["methods"][name] = {
            "hits": float((w * is_reg).sum()),
            "recall_pp": float(100.0 * (w * is_reg).sum() / R) if R > 0 else float("nan"),
            "AP": expected_ap_uniform_ties(s, is_reg),
        }
    return out


def simulation_power_regimes(B: int = 2000, seed: int = 20270303) -> dict:
    """
    Phase 2 SIMULATION ONLY: Multi-regime Monte Carlo design sensitivity & sample size
    (independent template/ID clusters) for detecting a Δ=10 pp paired recall gain.
    Explicitly labeled SIMULATION — NOT real OCR evidence.
    """
    rng = np.random.default_rng(seed)
    regimes = [
        {"name": "Neutral_M519_like", "p_reg": 0.04, "icc_sim": 0.05, "m_fields": 22, "delta_pp": 10.0, "p_disc": 0.25},
        {"name": "Adverse_Sparse_HighICC", "p_reg": 0.02, "icc_sim": 0.20, "m_fields": 22, "delta_pp": 10.0, "p_disc": 0.30},
        {"name": "Optimistic_Balanced", "p_reg": 0.08, "icc_sim": 0.02, "m_fields": 22, "delta_pp": 10.0, "p_disc": 0.20},
        {"name": "Severe_Degradation_Mix", "p_reg": 0.06, "icc_sim": 0.10, "m_fields": 22, "delta_pp": 10.0, "p_disc": 0.35},
    ]
    G_grid = [33, 100, 200, 304, 450]
    out = {"provenance": "SIMULATION", "B_per_cell": B, "seed": seed, "regimes": {}}
    for reg in regimes:
        # Simulate cluster-level paired recall differences using Beta-Binomial regression counts
        # and correlated discordant hit swaps calibrated to the specified regime.
        p_reg = reg["p_reg"]
        rho = reg["icc_sim"]
        m = reg["m_fields"]
        delta = reg["delta_pp"] / 100.0
        p_disc = reg["p_disc"]
        # Beta parameters for regression probability per cluster
        conc = max(1.0, (1.0 - rho) / rho) if rho > 0 else 1000.0
        alpha_r = p_reg * conc
        beta_r = (1.0 - p_reg) * conc
        p10 = 0.5 * (p_disc + delta)
        p01 = 0.5 * (p_disc - delta)
        p_same = max(0.0, 1.0 - p10 - p01)

        g_res = {}
        for G in G_grid:
            p_vals_arr = np.empty(B, dtype=np.float64)
            se_arr = np.empty(B, dtype=np.float64)
            zero_reg = 0
            for b in range(B):
                pi = rng.beta(alpha_r, beta_r, size=G)
                r_g = rng.binomial(m, pi)
                R_tot = int(r_g.sum())
                if R_tot < 2:
                    zero_reg += 1
                    p_vals_arr[b] = 1.0
                    se_arr[b] = np.nan
                    continue
                # Multinomial (+1, -1, 0) per regression event
                d_g = rng.multinomial(1, [p10, p01, p_same], size=R_tot)
                ev_diff = (d_g[:, 0] - d_g[:, 1]).astype(np.float64)
                # Aggregate by cluster using cumulative sums
                ends = np.cumsum(r_g)
                starts = np.concatenate(([0], ends[:-1]))
                num_g = np.array([ev_diff[s:e].sum() if e > s else 0.0 for s, e in zip(starts, ends)])
                est = num_g.sum() / R_tot
                # Cluster-robust ratio SE (Taylor linearization)
                res_g = num_g - est * r_g
                se = math.sqrt(float(np.sum(res_g ** 2))) / R_tot
                se_arr[b] = se * 100.0
                if se > 0:
                    t_stat = est / se
                    p_vals_arr[b] = float(2.0 * stats.t.sf(abs(t_stat), df=max(1, G - 1)))
                else:
                    p_vals_arr[b] = 1.0 if est == 0 else 0.0
            pwr = float(np.mean(p_vals_arr < 0.05) * 100.0)
            mc_se = math.sqrt((pwr / 100.0) * (1.0 - pwr / 100.0) / B) * 100.0
            g_res[str(G)] = {
                "power_pct": round(pwr, 2),
                "mc_se_pct": round(mc_se, 2),
                "median_se_pp": round(float(np.nanmedian(se_arr)), 2),
                "zero_reg_draws": int(zero_reg),
            }
        out["regimes"][reg["name"]] = {"params": reg, "results_by_G": g_res}
    return out


def main():
    t0 = time.time()
    print("=== GEMINI DEEP RESEARCH ROUND 3 — EXECUTION LOG ===")
    print(f"Python {sys.version.split()[0]} | {platform.platform()}")
    print(f"pandas {pd.__version__} | numpy {np.__version__} | scipy {stats.__name__}")

    d3 = pd.read_csv(BASE_DIR / "03_DocXPand_1800_fields.csv")
    d4 = pd.read_csv(BASE_DIR / "04_MIDV_factorial_792_rows.csv")
    d5 = pd.read_csv(BASE_DIR / "05_DocXPand_extended_labels.csv")
    d6 = pd.read_csv(BASE_DIR / "06_MIDV_deidentified_score_records.csv")
    d7 = pd.read_csv(BASE_DIR / "07_Round2_verified_tables.csv")

    results = {
        "meta": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
        },
        "phase0_checks": {},
        "phase1A_docxpand_s40": {},
        "phase1A_docxpand_boot": {},
        "phase1A_factorial_cells": [],
        "phase1A_factorial_2x2": {},
        "phase1B_purge_val_scenes": {},
        "phase1B_leave_one_layout_out": {},
        "phase1B_in_frame_only": {},
        "phase1B_s33c_allocation_reversal": {},
        "phase1C_mrz_dilution": {},
        "phase1D_rq1_arithmetic": {},
        "phase1D_mobile_studio_06": {},
        "phase1D_rq3_width": {},
        "phase2_simulation_power": {},
    }

    # --- PHASE 0: CROSS-CHECKS ---
    d5_in = d5[d5["outside_or_invalid"] == 0].copy()
    paid7 = d7[d7["source_table"] == "paid.csv"]
    paid_outcomes = {
        "total": int(len(paid7)),
        "loss": int((paid7["delta"].astype(float) < 0).sum()),
        "tie": int((paid7["delta"].astype(float) == 0).sum()),
        "gain": int((paid7["delta"].astype(float) > 0).sum()),
    }
    p0 = {
        "d3_rows": int(len(d3)),
        "d3_scenes": int(d3["scene_group"].nunique()),
        "d3_layouts": int(d3["layout_group"].nunique()),
        "d3_val_seen_rows": int((d3["scene_seen_in_validation"] == 1).sum()),
        "d3_outside_frame_rows": int((d3["outside_frame"] == 1).sum()),
        "d3_proj_width_min": float(d3["projected_width_at_h48"].min()),
        "d3_proj_width_max": float(d3["projected_width_at_h48"].max()),
        "d4_rows": int(len(d4)),
        "d4_unique_fields": int(d4["field_ordinal"].nunique()),
        "d4_unique_ids": int(d4["id_group"].nunique()),
        "d5_total_rows": int(len(d5)),
        "d5_in_frame_rows": int(len(d5_in)),
        "d5_images": int(d5_in["image_ordinal"].nunique()),
        "d5_scenes": int(d5_in["scene_group"].nunique()),
        "d5_Q": int((d5_in["strings_disagree"] == 1).sum()),
        "d5_R": int(((d5_in["v5_correct"] == 1) & (d5_in["medium_correct"] == 0)).sum()),
        "d6_rows": int(len(d6)),
        "d6_suites": {k: int(v) for k, v in d6["suite"].value_counts().items()},
        "d7_rows": int(len(d7)),
        "d7_paid_34": paid_outcomes,
    }
    results["phase0_checks"] = p0
    print(f"[Phase 0] d3={p0['d3_rows']} rows, {p0['d3_scenes']} scenes, {p0['d3_layouts']} layouts, val_seen={p0['d3_val_seen_rows']}, outside={p0['d3_outside_frame_rows']}, width=[{p0['d3_proj_width_min']:.2f}, {p0['d3_proj_width_max']:.2f}]")
    print(f"[Phase 0] d4={p0['d4_rows']} rows ({p0['d4_unique_fields']}x4, {p0['d4_unique_ids']} IDs)")
    print(f"[Phase 0] d5={p0['d5_total_rows']} total, {p0['d5_in_frame_rows']} in-frame, {p0['d5_images']} images, {p0['d5_scenes']} scenes, Q={p0['d5_Q']}, R={p0['d5_R']}")
    print(f"[Phase 0] d6={p0['d6_rows']} rows, suites={p0['d6_suites']}")
    print(f"[Phase 0] d7={p0['d7_rows']} rows, paid.csv={paid_outcomes}")

    # --- PHASE 1A: DocXPand S40 & Matched-Vocab ---
    for pname, old, new, fk in [
        ("v4_to_v5", "v4", "v5", 103),
        ("v5_to_small", "v5", "small", 95),
        ("v5_to_medium", "v5", "medium", 101),
        ("small_to_medium", "small", "medium", 68),
        ("medium_to_small", "medium", "small", 68),
    ]:
        r = eval_docxpand_pair(d3, old, new, fixed_k=fk)
        results["phase1A_docxpand_s40"][pname] = r
        m = r["methods"]
        print(f"[1A] {pname}: Q={r['Q']} R={r['R']} F={r['F']} D={r['D']} k={r['k']} | OldConf={m['OldConf']['hits']:.2f} LowEnt={m['LowEnt']['hits']:.2f} JointT4={m['JointT4']['hits']:.2f} Gate50={m['Gate50']['hits']:.2f}(drop={m['Gate50']['dropped_R']}) S19c={m['S19c']['hits']:.2f}(drop={m['S19c']['dropped_R']}) J_CONF={m['J_CONF']['hits']:.2f}")

    # Paired whole-scene bootstraps (B=10,000) for S->M and M->S (fixed k=68 & rounded 20%)
    print("[1A] Running paired whole-scene bootstrap B=10,000 for S->M and M->S...")
    results["phase1A_docxpand_boot"]["S_to_M_fixed_k68"] = fast_whole_cluster_bootstrap_doc(
        d3, "small", "medium", B=10000, seed=20270301 + 1568, fixed_k=68
    )
    results["phase1A_docxpand_boot"]["S_to_M_pct20"] = fast_whole_cluster_bootstrap_doc(
        d3, "small", "medium", B=10000, seed=20270301 + 1568, fixed_k=None
    )
    results["phase1A_docxpand_boot"]["M_to_S_fixed_k68"] = fast_whole_cluster_bootstrap_doc(
        d3, "medium", "small", B=10000, seed=20261231, fixed_k=68
    )
    results["phase1A_docxpand_boot"]["M_to_S_pct20"] = fast_whole_cluster_bootstrap_doc(
        d3, "medium", "small", B=10000, seed=20261231, fixed_k=None
    )
    for bk, bv in results["phase1A_docxpand_boot"].items():
        cj = bv["OldConf_minus_JointT4"]
        gc = bv["Gate50_minus_OldConf"]
        print(f"  Boot {bk}: C-JT4={cj['mean_pp']:+.2f} [{cj['lo_pp']:+.2f}, {cj['hi_pp']:+.2f}] p={cj['sign_tail_p']:.4f} | G50-C={gc['mean_pp']:+.2f} [{gc['lo_pp']:+.2f}, {gc['hi_pp']:+.2f}] | zero_ev={bv['zero_event_draws']} underfill={bv['underfill_draws']}")

    # Factorial 8 cells + 2x2 bootstrap
    for old, new in [("small", "medium"), ("v5", "medium")]:
        for cond in ["C00", "C01", "C10", "C11"]:
            fc = eval_factorial_cell(d4, cond, old, new)
            results["phase1A_factorial_cells"].append(fc)
            fm = fc["methods"]
            print(f"[1A-FACT] {old}->{new} {cond}: Q={fc['Q']} R={fc['R']} evIDs={fc['event_ids']} k={fc['k20']} | C={fm['OldConf']['hits']:.1f} E={fm['LowEnt']['hits']:.1f} J4={fm['JointT4']['hits']:.1f} G50={fm['Gate50']['hits']:.1f} S19={fm['S19c']['hits']:.1f} | calls Full={fc['logged_calls_full']} G50={fm['Gate50']['logged_calls']} S19={fm['S19c']['logged_calls']}")

    results["phase1A_factorial_2x2"] = factorial_2x2_bootstrap(d4, B=10000, seed=20270302)
    for m in ["small_ok", "medium_ok", "v5_ok"]:
        inter = results["phase1A_factorial_2x2"]["contrasts"][m]["interaction"]
        print(f"[1A-2x2] {m} interaction={inter['est']:+.2f} pp [{inter['lo']:+.2f}, {inter['hi']:+.2f}] p={inter['p_sign_tail']:.4f}")
    print(f"[1A-2x2] S->M reg={results['phase1A_factorial_2x2']['small_to_medium_total_reg']}, no_T4_drop={results['phase1A_factorial_2x2']['small_to_medium_no_t4_drop']}, same_len_sub={results['phase1A_factorial_2x2']['small_to_medium_same_len_sub']}")

    # --- PHASE 1B: VALIDATION-SCENE PURGE, LOLO (all 9), IN-FRAME, S33c ---
    d3_unseen = d3[d3["scene_seen_in_validation"] == 0].copy()
    print(f"[1B] Unseen validation-purged subset: {len(d3_unseen)} fields, {d3_unseen['scene_group'].nunique()} scenes")
    results["phase1B_purge_val_scenes"]["n_fields"] = int(len(d3_unseen))
    results["phase1B_purge_val_scenes"]["n_scenes"] = int(d3_unseen["scene_group"].nunique())
    results["phase1B_purge_val_scenes"]["S_to_M"] = eval_docxpand_pair(d3_unseen, "small", "medium", fixed_k=50)
    results["phase1B_purge_val_scenes"]["M_to_S"] = eval_docxpand_pair(d3_unseen, "medium", "small", fixed_k=50)
    results["phase1B_purge_val_scenes"]["v5_to_M"] = eval_docxpand_pair(d3_unseen, "v5", "medium", fixed_k=None)
    results["phase1B_purge_val_scenes"]["boot_S_to_M_k50"] = fast_whole_cluster_bootstrap_doc(
        d3_unseen, "small", "medium", B=10000, seed=20270305, fixed_k=50
    )
    results["phase1B_purge_val_scenes"]["boot_S_to_M_pct20"] = fast_whole_cluster_bootstrap_doc(
        d3_unseen, "small", "medium", B=10000, seed=20270305, fixed_k=None
    )
    results["phase1B_purge_val_scenes"]["boot_M_to_S_k50"] = fast_whole_cluster_bootstrap_doc(
        d3_unseen, "medium", "small", B=10000, seed=20270306, fixed_k=50
    )
    results["phase1B_purge_val_scenes"]["boot_M_to_S_pct20"] = fast_whole_cluster_bootstrap_doc(
        d3_unseen, "medium", "small", B=10000, seed=20270306, fixed_k=None
    )
    for kname in ["S_to_M", "M_to_S"]:
        rr = results["phase1B_purge_val_scenes"][kname]
        print(f"  Purge {kname}: Q={rr['Q']} R={rr['R']} k={rr['k']} | OldConf={rr['methods']['OldConf']['hits']:.1f} JointT4={rr['methods']['JointT4']['hits']:.1f} LowEnt={rr['methods']['LowEnt']['hits']:.1f} | gap={(rr['methods']['OldConf']['recall_pp']-rr['methods']['JointT4']['recall_pp']):+.2f} pp")
    for bname in ["boot_S_to_M_k50", "boot_S_to_M_pct20", "boot_M_to_S_k50", "boot_M_to_S_pct20"]:
        bb = results["phase1B_purge_val_scenes"][bname]["OldConf_minus_JointT4"]
        print(f"  Purge {bname}: C-JT4={bb['mean_pp']:+.2f} [{bb['lo_pp']:+.2f}, {bb['hi_pp']:+.2f}] p={bb['sign_tail_p']:.4f}")

    # Leave-one-layout-out (all 9 layouts)
    layouts = sorted(d3["layout_group"].unique())
    for pair_key, old, new, fk_full in [
        ("S_to_M", "small", "medium", 68),
        ("M_to_S", "medium", "small", 68),
        ("v5_to_M", "v5", "medium", 101),
    ]:
        lolo_rows = []
        for lg in layouts:
            sub = d3[d3["layout_group"] != lg]
            r20 = eval_docxpand_pair(sub, old, new, fixed_k=None)
            rfk = eval_docxpand_pair(sub, old, new, fixed_k=fk_full)
            lolo_rows.append({
                "omitted_layout": str(lg),
                "Q": r20["Q"], "R": r20["R"],
                "k20": r20["k"],
                "k20_OldConf": r20["methods"]["OldConf"]["hits"],
                "k20_JointT4": r20["methods"]["JointT4"]["hits"],
                "k20_LowEnt": r20["methods"]["LowEnt"]["hits"],
                "k20_C_minus_JT4_pp": r20["methods"]["OldConf"]["recall_pp"] - r20["methods"]["JointT4"]["recall_pp"],
                "fixed_k": fk_full,
                "fk_OldConf": rfk["methods"]["OldConf"]["hits"],
                "fk_JointT4": rfk["methods"]["JointT4"]["hits"],
                "fk_C_minus_JT4_pp": rfk["methods"]["OldConf"]["recall_pp"] - rfk["methods"]["JointT4"]["recall_pp"],
            })
        results["phase1B_leave_one_layout_out"][pair_key] = lolo_rows
        n_pos_k20 = sum(1 for x in lolo_rows if x["k20_C_minus_JT4_pp"] > 0)
        n_pos_fk = sum(1 for x in lolo_rows if x["fk_C_minus_JT4_pp"] > 0)
        print(f"[1B-LOLO] {pair_key}: Conf>JT4 in {n_pos_k20}/9 (20% rerank) and {n_pos_fk}/9 (fixed k={fk_full})")
        for lr in lolo_rows:
            if lr["k20_C_minus_JT4_pp"] <= 0 or lr["omitted_layout"] in ("L03", "3", "ID_CARD_TD2_B") or pair_key == "M_to_S":
                print(f"   omit {lr['omitted_layout']}: Q={lr['Q']} R={lr['R']} | k20={lr['k20']} C={lr['k20_OldConf']:.1f} J={lr['k20_JointT4']:.1f} ({lr['k20_C_minus_JT4_pp']:+.2f}pp) | fk={lr['fixed_k']} C={lr['fk_OldConf']:.1f} J={lr['fk_JointT4']:.1f} ({lr['fk_C_minus_JT4_pp']:+.2f}pp)")

    # Outside-frame removed sensitivity
    d3_inframe = d3[d3["outside_frame"] == 0].copy()
    for pair_key, old, new, fk in [("S_to_M", "small", "medium", 68), ("M_to_S", "medium", "small", 68), ("v5_to_M", "v5", "medium", 101)]:
        results["phase1B_in_frame_only"][pair_key] = {
            "n_fields": int(len(d3_inframe)),
            "pct20": eval_docxpand_pair(d3_inframe, old, new, fixed_k=None),
            "fixed_k": eval_docxpand_pair(d3_inframe, old, new, fixed_k=fk),
        }

    # S33c budget-allocation reversal on v5->M (pooled k=101, pooled k=99, 9-layout 20% quota k=99)
    q5m = d3[d3["v5_to_medium_disagree_w320"] == 1].copy()
    q5m["is_reg"] = ((q5m["v5_correct_w320"] == 1) & (q5m["medium_correct_w320"] == 0)).astype(np.int64)
    q5m["jt4"] = q5m["v5_t4_w320"] * (1.0 - q5m["medium_t4_w320"])
    pooled_99 = eval_docxpand_pair(d3, "v5", "medium", fixed_k=99)
    layout_rows = []
    tot_k, tot_c, tot_e, tot_j = 0, 0.0, 0.0, 0.0
    for lg in layouts:
        sl = q5m[q5m["layout_group"] == lg]
        kl = budget_20pct(len(sl))
        reg = sl["is_reg"].to_numpy(dtype=np.float64)
        wc = expected_inclusion_weights(sl["v5_confidence_w320"].to_numpy(), kl)
        we = expected_inclusion_weights(-sl["v5_entropy"].to_numpy(), kl)
        wj = expected_inclusion_weights(sl["jt4"].to_numpy(), kl)
        hc, he, hj = float((wc * reg).sum()), float((we * reg).sum()), float((wj * reg).sum())
        tot_k += kl; tot_c += hc; tot_e += he; tot_j += hj
        layout_rows.append({"layout": str(lg), "Q": int(len(sl)), "R": int(reg.sum()), "k_g": kl, "Conf": hc, "LowEnt": he, "JointT4": hj})
    results["phase1B_s33c_allocation_reversal"] = {
        "pooled_k101": {m: results["phase1A_docxpand_s40"]["v5_to_medium"]["methods"][m]["hits"] for m in ["OldConf", "LowEnt", "JointT4"]},
        "pooled_k99": {m: pooled_99["methods"][m]["hits"] for m in ["OldConf", "LowEnt", "JointT4"]},
        "per_layout_k99_total": {"k": tot_k, "OldConf": tot_c, "LowEnt": tot_e, "JointT4": tot_j},
        "per_layout_breakdown": layout_rows,
    }
    print(f"[1B-S33c] pooled k=99: C={pooled_99['methods']['OldConf']['hits']:.1f}, E={pooled_99['methods']['LowEnt']['hits']:.1f}, J={pooled_99['methods']['JointT4']['hits']:.1f} | per-layout k={tot_k}: C={tot_c:.1f}, E={tot_e:.1f}, J={tot_j:.1f}")

    # --- PHASE 1C: MRZ DILUTION (05 CSV) ---
    d5_in["is_reg"] = ((d5_in["v5_correct"] == 1) & (d5_in["medium_correct"] == 0)).astype(np.int64)
    d5_dis = d5_in[d5_in["strings_disagree"] == 1].copy()
    fk_stats = {}
    for fk, grp in d5_in.groupby("field_kind"):
        dis_g = grp[grp["strings_disagree"] == 1]
        Q_g = len(dis_g)
        R_g = int(dis_g["is_reg"].sum())
        fk_stats[fk] = {
            "scored": int(len(grp)),
            "Q": int(Q_g),
            "R": R_g,
            "rate_pct": float(100.0 * R_g / Q_g) if Q_g > 0 else 0.0,
            "event_scenes": int(dis_g.loc[dis_g["is_reg"] == 1, "scene_group"].nunique()),
        }
    ls_stats = []
    for ls, grp in d5_in.groupby("layout_side_group"):
        dis_g = grp[grp["strings_disagree"] == 1]
        mrz_g = dis_g[dis_g["field_kind"] == "MRZ"]
        non_g = dis_g[dis_g["field_kind"] != "MRZ"]
        ls_stats.append({
            "layout_side": str(ls),
            "scored": int(len(grp)),
            "Q": int(len(dis_g)),
            "R": int(dis_g["is_reg"].sum()),
            "MRZ_Q": int(len(mrz_g)),
            "MRZ_R": int(mrz_g["is_reg"].sum()),
            "nonMRZ_Q": int(len(non_g)),
            "nonMRZ_R": int(non_g["is_reg"].sum()),
        })
    mrz_q = fk_stats["MRZ"]["Q"]; mrz_r = fk_stats["MRZ"]["R"]
    non_q = len(d5_dis) - mrz_q; non_r = int(d5_dis["is_reg"].sum()) - mrz_r
    a, b, c, d = mrz_r, mrz_q - mrz_r, non_r, non_q - non_r
    or_crude = (a * d) / (b * c) if (b * c) > 0 else float("nan")
    # Layout-side weighted (unweighted average of rates where support > 0)
    mrz_rates = [x["MRZ_R"] / x["MRZ_Q"] for x in ls_stats if x["MRZ_Q"] > 0]
    non_rates = [x["nonMRZ_R"] / x["nonMRZ_Q"] for x in ls_stats if x["nonMRZ_Q"] > 0]
    # Hypergeometric random baseline k=209
    Q5, R5, k5 = len(d5_dis), int(d5_dis["is_reg"].sum()), budget_20pct(len(d5_dis))
    hg_mean = k5 * R5 / Q5
    hg_lo = int(stats.hypergeom.ppf(0.025, Q5, R5, k5))
    hg_hi = int(stats.hypergeom.ppf(0.975, Q5, R5, k5))
    results["phase1C_mrz_dilution"] = {
        "by_field_kind": fk_stats,
        "by_layout_side": ls_stats,
        "mrz_vs_nonmrz": {
            "mrz_R": mrz_r, "mrz_Q": mrz_q, "mrz_rate_pct": 100.0 * mrz_r / mrz_q,
            "nonmrz_R": non_r, "nonmrz_Q": non_q, "nonmrz_rate_pct": 100.0 * non_r / non_q,
            "crude_OR": float(or_crude),
            "unweighted_layout_mean_mrz_pct": float(100.0 * np.mean(mrz_rates)),
            "unweighted_layout_mean_nonmrz_pct": float(100.0 * np.mean(non_rates)),
            "layout_sides_with_MRZ_support": len(mrz_rates),
            "layout_sides_with_nonMRZ_support": len(non_rates),
        },
        "hypergeometric_k209": {"Q": Q5, "R": R5, "k": k5, "mean": float(hg_mean), "lo95": hg_lo, "hi95": hg_hi},
        "exact_mcnemar_power_R24": mcnemar_exact_power_curve(R=24),
    }
    print(f"[1C] MRZ={mrz_r}/{mrz_q} ({100*mrz_r/mrz_q:.2f}%) vs Non-MRZ={non_r}/{non_q} ({100*non_r/non_q:.2f}%), crude OR={or_crude:.4f}")
    print(f"[1C] Hypergeom k={k5}: mean={hg_mean:.2f}, central 95%=[{hg_lo}, {hg_hi}]")
    print(f"[1C] McNemar R=24, p01=0.12: power@20pp={results['phase1C_mrz_dilution']['exact_mcnemar_power_R24']['p01_0.12']['delta_20pp']:.1f}%, MDE80={results['phase1C_mrz_dilution']['exact_mcnemar_power_R24']['p01_0.12']['mde80_pp']:.1f} pp")

    # --- PHASE 1D: RQ1 ARITHMETIC, 06 MOBILE/STUDIO, RQ3 WIDTH ---
    results["phase1D_rq1_arithmetic"] = {
        "provenance": "AGGREGATE RECOMPUTED",
        "no_validation": {
            "transfer_err": 145, "transfer_adm": 644, "refit_err": 115, "refit_adm": 580,
            "extra_err": 30, "extra_corr": 34, "marginal_err_pct": 100.0 * 30 / 64,
            "correct_per_err": 34.0 / 30.0, "excess_pp_720": 100.0 * 30 / 720,
            "risk_transfer_pct": 100.0 * 145 / 644, "risk_refit_pct": 100.0 * 115 / 580,
        },
        "common_only": {
            "transfer_err": 86, "transfer_adm": 582, "refit_err": 70, "refit_adm": 532,
            "extra_err": 16, "extra_corr": 34, "marginal_err_pct": 100.0 * 16 / 50,
            "correct_per_err": 34.0 / 16.0, "excess_pp_720": 100.0 * 16 / 720,
        },
        "common_plus_presence": {
            "transfer_err": 14, "transfer_adm": 510, "refit_err": 13, "refit_adm": 475,
            "extra_err": 1, "extra_corr": 34, "marginal_err_pct": 100.0 * 1 / 35,
            "correct_per_err": 34.0 / 1.0, "excess_pp_720": 100.0 * 1 / 720,
            "risk_transfer_pct": 100.0 * 14 / 510, "risk_refit_pct": 100.0 * 13 / 475,
        },
        "high_acc_paradox_v5_to_v6": {
            "Q": 327, "R": 12, "k": 65, "ceiling_calls": 8502,
            "hypothetical_10pp_extra_hits": 1.2,
            "calls_per_extra_hit": 8502 / 1.2,
        },
    }

    # 06 Mobile queues & M20-SHARED Obuchowski + jackknife + bootstrap
    mq_45 = eval_mobile_queue(d6, "M519-PROSP", "rapid_v4", "rapid_v5")
    mq_56 = eval_mobile_queue(d6, "M519-PROSP", "rapid_v5", "pp_v6")
    m20s = d6[(d6["suite"] == "M20-ALL") & (d6["in_m20_shared"] == 1) & (d6["reader"] == "pp_v6")].copy()
    ob = obuchowski_paired_roc_diff(
        m20s["is_correct"].to_numpy(), m20s["native_conf"].to_numpy(),
        m20s["h_opt_t4"].to_numpy(), m20s["cluster_group"].to_numpy()
    )
    # Delete-one-cluster jackknife on M20-SHARED v6
    cl_uniq = np.sort(m20s["cluster_group"].unique())
    jk_diffs = []
    for cl in cl_uniq:
        sub = m20s[m20s["cluster_group"] != cl]
        jk_diffs.append((auroc_half_tie(sub["h_opt_t4"], sub["is_correct"]) - auroc_half_tie(sub["native_conf"], sub["is_correct"])) * 100.0)
    jk_arr = np.array(jk_diffs)
    jk_se = math.sqrt((len(jk_arr) - 1.0) * float(np.var(jk_arr, ddof=0)))
    jk_stat = ob["diff_pp"] / jk_se
    jk_p = float(2.0 * stats.t.sf(abs(jk_stat), df=len(jk_arr) - 1))
    # Paired ID-cluster bootstrap B=5000
    rng_m = np.random.default_rng(20261215)
    cl_groups = [m20s[m20s["cluster_group"] == c][["is_correct", "native_conf", "h_opt_t4"]].to_numpy() for c in cl_uniq]
    b_diffs = []
    for _ in range(5000):
        draw = rng_m.integers(0, len(cl_uniq), size=len(cl_uniq))
        arr = np.vstack([cl_groups[i] for i in draw])
        if arr[:, 0].min() == arr[:, 0].max():
            continue
        b_diffs.append((auroc_half_tie(arr[:, 2], arr[:, 0]) - auroc_half_tie(arr[:, 1], arr[:, 0])) * 100.0)
    b_arr = np.array(b_diffs)
    b_lo, b_hi = np.percentile(b_arr, [2.5, 97.5])
    results["phase1D_mobile_studio_06"] = {
        "M519_PROSP_v4_to_v5": mq_45,
        "M519_PROSP_v5_to_v6": mq_56,
        "M20_SHARED_v6_diagnostics": {
            "n_fields": int(len(m20s)),
            "n_errors": int((m20s["is_correct"] == 0).sum()),
            "obuchowski": ob,
            "jackknife": {
                "G": int(len(jk_arr)), "se_pp": float(jk_se),
                "stat": float(jk_stat), "raw_p_t": jk_p,
                "lo95": float(ob["diff_pp"] - stats.t.ppf(0.975, len(jk_arr) - 1) * jk_se),
                "hi95": float(ob["diff_pp"] + stats.t.ppf(0.975, len(jk_arr) - 1) * jk_se),
            },
            "bootstrap_5000": {
                "valid": int(len(b_arr)),
                "lo95": float(b_lo), "hi95": float(b_hi),
                "raw_p_sign_tail": sign_tail_p(b_arr),
            },
        },
    }
    print(f"[1D-06] M519-PROSP v4->v5: Q={mq_45['Q']} R={mq_45['R']} | C={mq_45['methods']['OldConf']['hits']:.1f} JT2={mq_45['methods']['JointT2']['hits']:.1f} JT4={mq_45['methods']['JointT4']['hits']:.1f}")
    print(f"[1D-06] M519-PROSP v5->v6: Q={mq_56['Q']} R={mq_56['R']} | C={mq_56['methods']['OldConf']['hits']:.1f} JT2={mq_56['methods']['JointT2']['hits']:.1f} JT4={mq_56['methods']['JointT4']['hits']:.1f}")
    print(f"[1D-06] M20-SHARED v6: diff={ob['diff_pp']:.2f} pp | Obuchowski SE={ob['se_pp']:.2f} t({ob['df_error_clusters']})={ob['stat']:.3f} p_t={ob['raw_p_t']:.4f} p_z={ob['raw_p_z']:.4f} | JK SE={jk_se:.2f} raw_p={jk_p:.4f} | Boot [{b_lo:.2f}, {b_hi:.2f}] raw_p={sign_tail_p(b_arr):.4f}")

    # RQ3 width 320->480 check
    width_res = {}
    for reader in ["v4", "v5", "small", "medium"]:
        flips = int(d3[f"{reader}_string_changed_width"].sum())
        unchanged = d3[d3[f"{reader}_string_changed_width"] == 0]
        t4_shift = int((np.abs(unchanged[f"{reader}_t4_w480"] - unchanged[f"{reader}_t4_w320"]) > 1e-7).sum())
        max_dc = float(np.abs(d3[f"{reader}_confidence_w480"] - d3[f"{reader}_confidence_w320"]).max())
        width_res[reader] = {
            "flips": flips,
            "unchanged_n": int(len(unchanged)),
            "unchanged_t4_shift_gt_1e-7": t4_shift,
            "max_abs_dconf": max_dc,
        }
    # Common queue Spearman & top-20% turnover for v5->M and S->M
    q_turn = {}
    for pair_key, col320, col480, old, new in [
        ("v5_to_medium", "v5_to_medium_disagree_w320", "v5_to_medium_disagree_w480", "v5", "medium"),
        ("small_to_medium", "small_to_medium_disagree_w320", "small_to_medium_disagree_w480", "small", "medium"),
    ]:
        cm = d3[(d3[col320] == 1) & (d3[col480] == 1)].copy()
        s320 = cm[f"{old}_t4_w320"] * (1.0 - cm[f"{new}_t4_w320"])
        s480 = cm[f"{old}_t4_w480"] * (1.0 - cm[f"{new}_t4_w480"])
        rho = float(stats.spearmanr(s320, s480).statistic)
        k_cm = budget_20pct(len(cm))
        w320 = expected_inclusion_weights(s320.to_numpy(), k_cm)
        w480 = expected_inclusion_weights(s480.to_numpy(), k_cm)
        turnover = float(np.sum(np.abs(w320 - w480)) / (2.0 * k_cm))
        q_turn[pair_key] = {"common_Q": int(len(cm)), "spearman_rho": rho, "k": k_cm, "slot_turnover_pct": turnover * 100.0}
    results["phase1D_rq3_width"] = {
        "projected_width_min_px": float(d3["projected_width_at_h48"].min()),
        "projected_width_max_px": float(d3["projected_width_at_h48"].max()),
        "stratum_gt_320_count": int((d3["projected_width_at_h48"] > 320.0).sum()),
        "per_reader": width_res,
        "common_disagreement_rank_stability": q_turn,
    }
    print(f"[1D-RQ3] width range=[{results['phase1D_rq3_width']['projected_width_min_px']:.2f}, {results['phase1D_rq3_width']['projected_width_max_px']:.2f}] (>320: {results['phase1D_rq3_width']['stratum_gt_320_count']}) | Medium flips={width_res['medium']['flips']} stable_shift={width_res['medium']['unchanged_t4_shift_gt_1e-7']}")
    print(f"[1D-RQ3] v5->M Spearman={q_turn['v5_to_medium']['spearman_rho']:.3f} turnover={q_turn['v5_to_medium']['slot_turnover_pct']:.1f}% | S->M Spearman={q_turn['small_to_medium']['spearman_rho']:.3f} turnover={q_turn['small_to_medium']['slot_turnover_pct']:.1f}%")

    # --- PHASE 2: MULTI-REGIME MONTE CARLO POWER SIMULATION ---
    print("[Phase 2] Running multi-regime Monte Carlo power simulation (B=2,000/cell)...")
    results["phase2_simulation_power"] = simulation_power_regimes(B=2000, seed=20270303)
    for rname, rdata in results["phase2_simulation_power"]["regimes"].items():
        g33 = rdata["results_by_G"]["33"]["power_pct"]
        g304 = rdata["results_by_G"]["304"]["power_pct"]
        g450 = rdata["results_by_G"]["450"]["power_pct"]
        print(f"  SIM {rname}: power@G=33 -> {g33:.1f}%, G=304 -> {g304:.1f}%, G=450 -> {g450:.1f}%")

    # Save JSON
    out_json = OUT_DIR / "round3_results.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Build flat summary CSV
    flat_rows = []
    for pname, r in results["phase1A_docxpand_s40"].items():
        for mname, md in r["methods"].items():
            flat_rows.append({
                "section": "1A_DocXPand", "queue": pname, "k": r["k"], "Q": r["Q"], "R": r["R"],
                "method": mname, "hits": round(md["hits"], 4),
                "recall_pp": round(md["recall_pp"], 2), "precision_pp": round(md.get("precision_pp", float("nan")), 2),
                "provenance": "REAL-DATA RECOMPUTED (row-level)",
            })
    for fc in results["phase1A_factorial_cells"]:
        for mname, md in fc["methods"].items():
            flat_rows.append({
                "section": "1A_Factorial", "queue": f"{fc['pair']}_{fc['condition']}", "k": fc["k20"],
                "Q": fc["Q"], "R": fc["R"], "method": mname, "hits": round(md["hits"], 4),
                "recall_pp": round(md["recall_pp"], 2), "precision_pp": round(md.get("precision_pp", float("nan")), 2),
                "provenance": "REAL-DATA RECOMPUTED (row-level)",
            })
    pd.DataFrame(flat_rows).to_csv(OUT_DIR / "round3_summary_tables.csv", index=False)

    elapsed = time.time() - t0
    print(f"\nDONE in {elapsed:.1f}s -> {out_json}, {OUT_DIR / 'round3_summary_tables.csv'}")


if __name__ == "__main__":
    main()