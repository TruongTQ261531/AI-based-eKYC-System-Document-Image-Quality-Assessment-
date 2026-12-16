"""Statistical Evaluation, Prevalence-Invariant Metrics, Document-Clustered Bootstrap,
Holm-Bonferroni Correction, and Clustered Power Analysis (Sec 11-12).
"""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Sequence, Tuple

import numpy as np


def average_precision_exact(y_true: Sequence[int], scores: Sequence[float]) -> float:
    """Exact Average Precision matching scripts/verify_acceptance_gates_v2.py."""
    y = [int(v) for v in y_true]
    s = [float(v) for v in scores]
    n_pos = sum(y)
    if n_pos == 0:
        return 0.0
    pairs = sorted(zip(s, y), key=lambda t: t[0], reverse=True)
    tp = 0
    fp = 0
    prev_recall = 0.0
    ap = 0.0
    i = 0
    n = len(pairs)
    while i < n:
        j = i
        while j < n and pairs[j][0] == pairs[i][0]:
            if pairs[j][1] == 1:
                tp += 1
            else:
                fp += 1
            j += 1
        recall = tp / n_pos
        precision = tp / (tp + fp)
        ap += (recall - prev_recall) * precision
        prev_recall = recall
        i = j
    return float(ap)


def prevalence_standardized_ap(y_true: Sequence[int], scores: Sequence[float], pi_ref: float = 0.20) -> float:
    """Prevalence-Standardized Average Precision (reweighted to fixed reference prevalence pi_ref).

    Eliminates prevalence-distortion artifact (P1.4) when comparing transfer across domains
    with different regression base rates.
    """
    y = [int(v) for v in y_true]
    s = [float(v) for v in scores]
    n_pos = sum(y)
    n_neg = len(y) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.0
    w_pos = pi_ref / n_pos
    w_neg = (1.0 - pi_ref) / n_neg

    pairs = sorted(zip(s, y), key=lambda t: t[0], reverse=True)
    tp_w = 0.0
    fp_w = 0.0
    prev_recall = 0.0
    ap = 0.0
    i = 0
    n = len(pairs)
    while i < n:
        j = i
        while j < n and pairs[j][0] == pairs[i][0]:
            if pairs[j][1] == 1:
                tp_w += w_pos
            else:
                fp_w += w_neg
            j += 1
        recall = tp_w / pi_ref
        precision = tp_w / max(tp_w + fp_w, 1e-15)
        ap += (recall - prev_recall) * precision
        prev_recall = recall
        i = j
    return float(ap)


def auroc_exact(y_true: Sequence[int], scores: Sequence[float]) -> float:
    """Exact tie-aware AUROC (Mann-Whitney U statistic)."""
    y = [int(v) for v in y_true]
    s = [float(v) for v in scores]
    n_pos = sum(y)
    n_neg = len(y) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    pairs = sorted(zip(s, y), key=lambda t: t[0])
    rank_sum_pos = 0.0
    i = 0
    n = len(pairs)
    while i < n:
        j = i
        while j < n and pairs[j][0] == pairs[i][0]:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        n_p_tie = sum(1 for k in range(i, j) if pairs[k][1] == 1)
        rank_sum_pos += n_p_tie * avg_rank
        i = j
    u = rank_sum_pos - n_pos * (n_pos + 1) / 2.0
    return float(u / (n_pos * n_neg))


def _top_k_indices(scores: Sequence[float], budget_frac: float) -> List[int]:
    n = len(scores)
    k = max(1, int(math.floor(budget_frac * n)))
    return sorted(range(n), key=lambda i: (-float(scores[i]), i))[:k]


def recall_at_budget(y_true: Sequence[int], scores: Sequence[float], budget_frac: float = 0.20) -> float:
    n_pos = sum(int(v) for v in y_true)
    if n_pos == 0:
        return 0.0
    top = _top_k_indices(scores, budget_frac)
    return float(sum(int(y_true[i]) for i in top) / n_pos)


def precision_at_budget(y_true: Sequence[int], scores: Sequence[float], budget_frac: float = 0.15) -> float:
    if not y_true:
        return 0.0
    top = _top_k_indices(scores, budget_frac)
    return float(sum(int(y_true[i]) for i in top) / len(top))


def sh_fpr_at_budget(is_old_sh: Sequence[int], scores: Sequence[float], budget_frac: float = 0.20) -> float:
    """False positive rate on Old-Model Stable Hallucination progressions inside top budget."""
    n_sh = sum(int(v) for v in is_old_sh)
    if n_sh == 0:
        return 0.0
    top = _top_k_indices(scores, budget_frac)
    return float(sum(int(is_old_sh[i]) for i in top) / n_sh)


def cost_aware_apfd(y_true: Sequence[int], scores: Sequence[float], weights: Optional[Sequence[float]] = None) -> float:
    """Cost-Aware Average Percentage of Faults Detected (APFDc, weighted by field severity)."""
    n = len(y_true)
    if n == 0:
        return 0.0
    w = [1.0] * n if weights is None else [float(v) for v in weights]
    order = sorted(range(n), key=lambda i: (-float(scores[i]), i))
    total_w = sum(w[i] for i in order if int(y_true[i]) == 1)
    if total_w <= 0.0:
        return 0.0
    # APFDc = sum_{fault i} w_i * (n - rank_i + 0.5) / (n * sum w_i)
    num = 0.0
    for rank_0, idx in enumerate(order):
        if int(y_true[idx]) == 1:
            num += w[idx] * (n - (rank_0 + 1) + 0.5)
    return float(num / (n * total_w))


def document_clustered_paired_bootstrap(
    doc_ids: Sequence[Any],
    y_true: Sequence[int],
    scores_a: Sequence[float],
    scores_b: Sequence[float],
    metric_fn: Callable[[Sequence[int], Sequence[float]], float] = prevalence_standardized_ap,
    n_boot: int = 2000,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Document-Clustered Paired Bootstrap (primary unit = unique doc_id, B >= 2000).

    Returns observed metric_a, metric_b, delta = a - b, 95% CI on delta, and two-sided
    paired bootstrap p-value matching the exact endpoint.
    """
    by_doc: Dict[Any, List[int]] = {}
    for i, did in enumerate(doc_ids):
        by_doc.setdefault(did, []).append(i)
    unique_docs = sorted(by_doc.keys(), key=str)
    n_docs = len(unique_docs)

    obs_a = float(metric_fn(y_true, scores_a))
    obs_b = float(metric_fn(y_true, scores_b))
    obs_delta = obs_a - obs_b

    if n_docs < 2:
        return {
            "n_docs": n_docs,
            "n_samples": len(y_true),
            "metric_a": obs_a,
            "metric_b": obs_b,
            "delta": obs_delta,
            "ci95_low": obs_delta,
            "ci95_high": obs_delta,
            "p_two_sided": 1.0,
            "boot_sd": 0.0,
        }

    rng = np.random.default_rng(seed)
    deltas = []
    for _ in range(n_boot):
        chosen = rng.integers(0, n_docs, size=n_docs)
        idxs: List[int] = []
        for ci in chosen:
            idxs.extend(by_doc[unique_docs[int(ci)]])
        yb = [y_true[i] for i in idxs]
        if sum(yb) == 0 or sum(yb) == len(yb):
            continue
        sa = [scores_a[i] for i in idxs]
        sb = [scores_b[i] for i in idxs]
        deltas.append(float(metric_fn(yb, sa)) - float(metric_fn(yb, sb)))

    if not deltas:
        return {
            "n_docs": n_docs,
            "n_samples": len(y_true),
            "metric_a": obs_a,
            "metric_b": obs_b,
            "delta": obs_delta,
            "ci95_low": obs_delta,
            "ci95_high": obs_delta,
            "p_two_sided": 1.0,
            "boot_sd": 0.0,
        }

    arr = np.asarray(deltas, dtype=np.float64)
    ci_lo = float(np.percentile(arr, 2.5))
    ci_hi = float(np.percentile(arr, 97.5))
    # Two-sided sign-flip / percentile-based bootstrap p-value
    p_le = float((np.sum(arr <= 0.0) + 1.0) / (len(arr) + 1.0))
    p_ge = float((np.sum(arr >= 0.0) + 1.0) / (len(arr) + 1.0))
    p_two = min(1.0, 2.0 * min(p_le, p_ge))
    return {
        "n_docs": n_docs,
        "n_samples": len(y_true),
        "n_valid_boot": int(len(arr)),
        "metric_a": obs_a,
        "metric_b": obs_b,
        "delta": obs_delta,
        "ci95_low": ci_lo,
        "ci95_high": ci_hi,
        "p_two_sided": p_two,
        "boot_sd": float(np.std(arr, ddof=1)),
    }


def holm_bonferroni(p_values: Sequence[float]) -> List[float]:
    """Exact Holm-Bonferroni step-down adjusted p-values preserving original order."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda t: float(t[1]))
    adj = [0.0] * m
    running_max = 0.0
    for rank, (orig_i, p) in enumerate(indexed):
        val = min(1.0, float(p) * (m - rank))
        running_max = max(running_max, val)
        adj[orig_i] = running_max
    return adj


def clustered_power_n_docs(
    mpies: float,
    sd_doc: float,
    alpha: float = 0.05,
    n_hypotheses_holm: int = 1,
    power: float = 0.80,
) -> int:
    """Document-clustered paired power analysis: required N_docs_dis to achieve target power."""
    if mpies <= 0.0:
        raise ValueError("mpies must be positive")
    from scipy.stats import norm
    alpha_eff = alpha / max(1, n_hypotheses_holm)
    z_alpha = float(norm.ppf(1.0 - alpha_eff / 2.0))
    z_beta = float(norm.ppf(power))
    n_req = ((z_alpha + z_beta) * sd_doc / mpies) ** 2
    return int(math.ceil(n_req))
