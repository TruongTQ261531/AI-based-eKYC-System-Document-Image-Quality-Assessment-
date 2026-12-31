"""P1: Paired regression-hit overlap and scene-clustered bootstrap for Small -> Medium (DocXPand-25k).

Strictly reproduces the locked 83/77 and 48/32 counts from antigravity_delta/data/impact.json,
verifies 1-to-1 alignment across width.jsonl, revision13/test.json, reviewer_artifact_v12/results/doc_scores.json,
and revision13/scene_groups.json, then quantifies hit overlap, per-scene / per-layout contributions,
and whole-scene paired cluster bootstrap uncertainty (never splitting a scene across layouts).
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "revision13"))
sys.path.insert(0, str(ROOT / "reviewer_artifact_v12"))
sys.path.insert(0, str(ROOT / "antigravity_delta" / "src"))

from analyze import weights as tie_weights  # noqa: E402
from stats13 import ap as expected_ap, rank as tie_rank  # noqa: E402

SEED_DEFAULT = 20261231
DRAWS_DEFAULT = 10000


def load_aligned_small_medium(root: Path = ROOT) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Load and cross-verify all 1,800 DocXPand fields across the four frozen numeric sources."""
    width_all = [
        json.loads(x)
        for x in (root / "antigravity_delta" / "data" / "width.jsonl").read_bytes().splitlines()
    ]
    assert len(width_all) == 1896, f"Expected 1896 rows in width.jsonl, got {len(width_all)}"
    width_doc = width_all[96:]

    test_rows = json.loads((root / "revision13" / "test.json").read_bytes())
    doc_rows = json.loads((root / "reviewer_artifact_v12" / "results" / "doc_scores.json").read_bytes())
    scene_groups = json.loads((root / "revision13" / "scene_groups.json").read_bytes())
    impact = json.loads((root / "antigravity_delta" / "data" / "impact.json").read_bytes())

    assert len(width_doc) == len(test_rows) == len(doc_rows) == len(scene_groups[1]) == 1800

    # Verify strict 1-to-1 bijection between doc_scores['scene'] and scene_groups[1]
    d2s: Dict[str, set] = defaultdict(set)
    s2d: Dict[int, set] = defaultdict(set)
    for d, sg_id in zip(doc_rows, scene_groups[1], strict=True):
        d2s[d["scene"]].add(int(sg_id))
        s2d[int(sg_id)].add(d["scene"])
    assert all(len(v) == 1 for v in d2s.values()), "Non-unique doc_scene -> scene_group mapping"
    assert all(len(v) == 1 for v in s2d.values()), "Non-unique scene_group -> doc_scene mapping"

    records: List[Dict[str, Any]] = []
    for i, (w, t, d, sg_id) in enumerate(zip(width_doc, test_rows, doc_rows, scene_groups[1], strict=True)):
        assert d["unit"] == t["i"] == i
        # Small = index 2, Medium = index 3
        s_ok = int(w[2][2][2])
        m_ok = int(w[2][3][2])
        s_conf = float(w[2][2][4])
        m_conf = float(w[2][3][4])
        s_t4 = float(w[2][2][5])
        m_t4 = float(w[2][3][5])
        disagree = bool(w[3][0][3])

        # Cross-verify against revision13/test.json
        assert s_ok == int(t["r"][2]["ok"]) and m_ok == int(t["r"][3]["ok"])
        assert abs(s_conf - float(t["r"][2]["conf"])) < 2e-6
        assert abs(m_conf - float(t["r"][3]["conf"])) < 2e-6
        if "t4" in t["r"][2]:
            assert abs(s_t4 - float(t["r"][2]["t4"])) < 1e-7
        if "t4" in t["r"][3]:
            assert abs(m_t4 - float(t["r"][3]["t4"])) < 1e-7

        regression = int(s_ok == 1 and m_ok == 0)
        recovery = int(s_ok == 0 and m_ok == 1)
        assert not (regression and not disagree), f"Regression without disagreement at unit {i}"
        assert not (recovery and not disagree), f"Recovery without disagreement at unit {i}"
        assert not (s_ok == 1 and m_ok == 1 and disagree), f"Both correct yet disagree at unit {i}"

        records.append({
            "unit": i,
            "layout": d["template"],
            "layout_idx": int(t["g"]),
            "scene": d["scene"],
            "scene_group": int(sg_id),
            "outside": bool(d["outside"]),
            "small_ok": s_ok,
            "medium_ok": m_ok,
            "disagree": disagree,
            "regression": regression,
            "recovery": recovery,
            "double_failure": int(disagree and s_ok == 0 and m_ok == 0),
            "small_conf": s_conf,
            "medium_conf": m_conf,
            "small_t4": s_t4,
            "medium_t4": m_t4,
            "joint_t4": s_t4 * (1.0 - m_t4),
            "small_entropy": float(t["r"][2]["entropy"]),
            "low_entropy": 1.0 - float(t["r"][2]["entropy"]),
            "conf_drop": s_conf - m_conf,
        })

    # Reproduce locked Small -> Medium counts from impact.json BEFORE any new analysis
    matched = impact["Doc"]["matched"]
    small_sum = sum(r["small_ok"] for r in records)
    med_sum = sum(r["medium_ok"] for r in records)
    q_rows = [r for r in records if r["disagree"]]
    reg_sum = sum(r["regression"] for r in q_rows)
    fix_sum = sum(r["recovery"] for r in q_rows)

    assert small_sum == matched["small"] == 1341
    assert med_sum == matched["medium"] == 1335
    assert len(q_rows) == matched["changes"] == 338
    assert reg_sum == matched["regressions"] == 83
    assert fix_sum == matched["fixes"] == 77

    k = round(len(q_rows) / 5)
    assert k == matched["conf"]["k"] == matched["joint"]["k"] == 68
    y_q = np.array([r["regression"] for r in q_rows], dtype=int)
    s_conf_q = np.array([r["small_conf"] for r in q_rows], dtype=float)
    s_joint_q = np.array([r["joint_t4"] for r in q_rows], dtype=float)

    w_conf = tie_weights(s_conf_q, k)
    w_joint = tie_weights(s_joint_q, k)
    hits_conf = float(w_conf @ y_q)
    hits_joint = float(w_joint @ y_q)
    ap_conf = float(expected_ap(y_q, tie_rank(s_conf_q)))
    ap_joint = float(expected_ap(y_q, tie_rank(s_joint_q)))

    assert math.isclose(hits_conf, matched["conf"]["hits"], abs_tol=1e-9) and math.isclose(hits_conf, 48.0, abs_tol=1e-9)
    assert math.isclose(hits_joint, matched["joint"]["hits"], abs_tol=1e-9) and math.isclose(hits_joint, 32.0, abs_tol=1e-9)
    assert math.isclose(ap_conf, matched["conf"]["ap"], abs_tol=1e-9)
    assert math.isclose(ap_joint, matched["joint"]["ap"], abs_tol=1e-9)

    repro_receipt = {
        "n_fields": 1800,
        "small_correct": small_sum,
        "medium_correct": med_sum,
        "changes": len(q_rows),
        "regressions": reg_sum,
        "fixes": fix_sum,
        "double_failures": sum(r["double_failure"] for r in q_rows),
        "k": k,
        "conf_hits": hits_conf,
        "joint_hits": hits_joint,
        "conf_ap": ap_conf,
        "joint_ap": ap_joint,
        "scene_bijection_verified": True,
        "distinct_scenes_total": len(d2s),
    }
    return records, repro_receipt


def deterministic_topk_mask(scores: np.ndarray, k: int, tie_order: Sequence[int]) -> np.ndarray:
    """Pre-specified deterministic tie-break: higher score first, then ascending tie_order (unit id)."""
    order = sorted(range(len(scores)), key=lambda i: (-float(scores[i]), int(tie_order[i])))
    mask = np.zeros(len(scores), dtype=float)
    for idx in order[:k]:
        mask[idx] = 1.0
    return mask


def boundary_tie_summary(scores: np.ndarray, y: np.ndarray, k: int) -> Dict[str, Any]:
    """Inspect whether ties occur at the top-k cutoff boundary."""
    a = np.asarray(scores, dtype=float)
    edge = float(np.partition(a, -k)[-k])
    high = a > edge
    tie = a == edge
    n_high = int(high.sum())
    n_tie = int(tie.sum())
    slots_left = k - n_high
    has_boundary_split = bool(n_tie > 1 and 0 < slots_left < n_tie)
    return {
        "edge_score": edge,
        "strictly_above": n_high,
        "tied_at_edge": n_tie,
        "slots_for_edge": int(slots_left),
        "boundary_split": has_boundary_split,
        "edge_weight": float(slots_left / n_tie),
        "regressions_at_edge": int(y[tie].sum()),
    }


def overlap_decomposition(
    w_conf: np.ndarray,
    w_joint: np.ndarray,
    y: np.ndarray,
) -> Dict[str, float]:
    """Compute exact expected four-way hit decomposition under uniform boundary tie weights.

    When w_conf, w_joint in {0, 1} on all regressions, these values are exact integer counts.
    Under fractional boundary ties, products w_c*w_j give exact expectations under independent
    uniform tie-breaking across the two methods; marginal totals remain invariant.
    """
    reg_mask = y == 1
    wc = w_conf[reg_mask]
    wj = w_joint[reg_mask]
    both = float(np.sum(wc * wj))
    conf_only = float(np.sum(wc * (1.0 - wj)))
    joint_only = float(np.sum((1.0 - wc) * wj))
    neither = float(np.sum((1.0 - wc) * (1.0 - wj)))
    r_tot = float(reg_mask.sum())
    assert math.isclose(both + conf_only + joint_only + neither, r_tot, abs_tol=1e-9)
    assert math.isclose(both + conf_only, float(wc.sum()), abs_tol=1e-9)
    assert math.isclose(both + joint_only, float(wj.sum()), abs_tol=1e-9)
    is_exact_integer = bool(
        np.all((wc == 0.0) | (wc == 1.0)) and np.all((wj == 0.0) | (wj == 1.0))
    )
    return {
        "total_regressions": int(r_tot),
        "both_hit": both,
        "conf_only": conf_only,
        "joint_only": joint_only,
        "both_miss": neither,
        "conf_hits": float(wc.sum()),
        "joint_hits": float(wj.sum()),
        "diff_conf_minus_joint_hits": float(wc.sum() - wj.sum()),
        "diff_joint_minus_conf_hits": float(wj.sum() - wc.sum()),
        "diff_conf_minus_joint_recall_pp": float(100.0 * (wc.sum() - wj.sum()) / r_tot) if r_tot > 0 else 0.0,
        "diff_joint_minus_conf_recall_pp": float(100.0 * (wj.sum() - wc.sum()) / r_tot) if r_tot > 0 else 0.0,
        "exact_integer_on_regressions": is_exact_integer,
        "jaccard_hits": float(both / (both + conf_only + joint_only)) if (both + conf_only + joint_only) > 0 else 0.0,
    }


def scene_cluster_bootstrap(
    records: Sequence[Dict[str, Any]],
    budget_mode: str = "pct20",
    fixed_k: int = 68,
    draws: int = DRAWS_DEFAULT,
    seed: int = SEED_DEFAULT,
) -> Dict[str, Any]:
    """Paired whole-scene cluster bootstrap for Small -> Medium review comparison.

    Groups all 1,800 fields strictly by verified scene key (never splitting a scene across layouts).
    In each draw, resamples M=1,568 whole scenes with replacement, rebuilds the disagreement queue,
    applies the equal-budget top-k selection rule with exact tie weights, and recomputes
    Joint T4 minus Confidence recall (pp), hits, and AP.
    """
    assert budget_mode in ("pct20", "fixed_k")
    by_scene: Dict[str, List[int]] = defaultdict(list)
    for idx, r in enumerate(records):
        by_scene[r["scene"]].append(idx)
    scene_keys = sorted(by_scene.keys())
    n_scenes = len(scene_keys)

    # Pre-pack per-scene disagreement arrays for fast vectorized resampling
    disagree_arr = np.array([r["disagree"] for r in records], dtype=bool)
    reg_arr = np.array([r["regression"] for r in records], dtype=int)
    conf_arr = np.array([r["small_conf"] for r in records], dtype=float)
    joint_arr = np.array([r["joint_t4"] for r in records], dtype=float)
    ent_arr = np.array([r["low_entropy"] for r in records], dtype=float)

    # Each scene stores only its disagreeing field indices (scenes with 0 disagreements contribute nothing to Q)
    scene_q_idxs = [
        np.array([i for i in by_scene[sk] if disagree_arr[i]], dtype=int)
        for sk in scene_keys
    ]
    nonempty_flag = np.array([len(a) > 0 for a in scene_q_idxs], dtype=bool)

    rng = np.random.default_rng(seed)
    delta_rec_j_minus_c: List[float] = []
    delta_hits_j_minus_c: List[float] = []
    delta_ap_j_minus_c: List[float] = []
    delta_rec_e_minus_c: List[float] = []
    conf_rec_draws: List[float] = []
    joint_rec_draws: List[float] = []
    q_sizes: List[int] = []
    r_counts: List[int] = []
    invalid_draws = 0

    for _ in range(draws):
        sampled = rng.integers(0, n_scenes, size=n_scenes)
        active = sampled[nonempty_flag[sampled]]
        if len(active) == 0:
            invalid_draws += 1
            continue
        idxs = np.concatenate([scene_q_idxs[c] for c in active])
        n_q = len(idxs)
        y = reg_arr[idxs]
        n_r = int(y.sum())
        if n_r == 0 or n_q == 0:
            invalid_draws += 1
            continue

        k_b = max(1, round(n_q / 5)) if budget_mode == "pct20" else min(fixed_k, n_q)
        if k_b <= 0 or k_b > n_q:
            invalid_draws += 1
            continue

        sc = conf_arr[idxs]
        sj = joint_arr[idxs]
        se = ent_arr[idxs]

        wc = tie_weights(sc, k_b)
        wj = tie_weights(sj, k_b)
        we = tie_weights(se, k_b)

        hc = float(wc @ y)
        hj = float(wj @ y)
        he = float(we @ y)

        rc = 100.0 * hc / n_r
        rj = 100.0 * hj / n_r
        re_ = 100.0 * he / n_r

        conf_rec_draws.append(rc)
        joint_rec_draws.append(rj)
        delta_rec_j_minus_c.append(rj - rc)
        delta_hits_j_minus_c.append(hj - hc)
        delta_rec_e_minus_c.append(re_ - rc)
        if n_r < n_q:
            ap_c = float(expected_ap(y, tie_rank(sc)))
            ap_j = float(expected_ap(y, tie_rank(sj)))
            delta_ap_j_minus_c.append(100.0 * (ap_j - ap_c))
        q_sizes.append(n_q)
        r_counts.append(n_r)

    def summarize(vals: List[float]) -> Dict[str, Any]:
        arr = np.asarray(vals, dtype=float)
        B = len(arr)
        lo, hi = np.percentile(arr, [2.5, 97.5])
        p_le = (1.0 + float(np.sum(arr <= 0.0))) / (B + 1.0)
        p_ge = (1.0 + float(np.sum(arr >= 0.0))) / (B + 1.0)
        p_two = min(1.0, 2.0 * min(p_le, p_ge))
        return {
            "mean": float(arr.mean()),
            "sd": float(arr.std(ddof=1)),
            "ci95_lo": float(lo),
            "ci95_hi": float(hi),
            "p_two_sided_sign_tail": float(p_two),
            "valid_draws": int(B),
        }

    # Point estimates on original cohort
    q_orig = np.flatnonzero(disagree_arr)
    y_orig = reg_arr[q_orig]
    k_orig = max(1, round(len(q_orig) / 5)) if budget_mode == "pct20" else fixed_k
    hc0 = float(tie_weights(conf_arr[q_orig], k_orig) @ y_orig)
    hj0 = float(tie_weights(joint_arr[q_orig], k_orig) @ y_orig)
    he0 = float(tie_weights(ent_arr[q_orig], k_orig) @ y_orig)
    r0 = int(y_orig.sum())
    ap_c0 = float(expected_ap(y_orig, tie_rank(conf_arr[q_orig])))
    ap_j0 = float(expected_ap(y_orig, tie_rank(joint_arr[q_orig])))

    d_rec = summarize(delta_rec_j_minus_c)
    d_hits = summarize(delta_hits_j_minus_c)
    d_ap = summarize(delta_ap_j_minus_c)
    d_ent = summarize(delta_rec_e_minus_c)

    return {
        "budget_mode": budget_mode,
        "fixed_k": fixed_k if budget_mode == "fixed_k" else None,
        "seed": seed,
        "requested_draws": draws,
        "valid_draws": len(delta_rec_j_minus_c),
        "invalid_draws": invalid_draws,
        "n_scene_clusters": n_scenes,
        "point": {
            "k": k_orig,
            "q": len(q_orig),
            "regressions": r0,
            "conf_hits": hc0,
            "joint_hits": hj0,
            "low_entropy_hits": he0,
            "conf_recall_pp": 100.0 * hc0 / r0,
            "joint_recall_pp": 100.0 * hj0 / r0,
            "low_entropy_recall_pp": 100.0 * he0 / r0,
            "joint_minus_conf_recall_pp": 100.0 * (hj0 - hc0) / r0,
            "conf_minus_joint_recall_pp": 100.0 * (hc0 - hj0) / r0,
            "joint_minus_conf_hits": hj0 - hc0,
            "conf_minus_joint_hits": hc0 - hj0,
            "joint_minus_conf_ap_pp": 100.0 * (ap_j0 - ap_c0),
            "low_entropy_minus_conf_recall_pp": 100.0 * (he0 - hc0) / r0,
        },
        "joint_minus_conf_recall_pp": d_rec,
        "conf_minus_joint_recall_pp": {
            "mean": -d_rec["mean"],
            "sd": d_rec["sd"],
            "ci95_lo": -d_rec["ci95_hi"],
            "ci95_hi": -d_rec["ci95_lo"],
            "p_two_sided_sign_tail": d_rec["p_two_sided_sign_tail"],
            "valid_draws": d_rec["valid_draws"],
        },
        "joint_minus_conf_hits": d_hits,
        "conf_minus_joint_hits": {
            "mean": -d_hits["mean"],
            "sd": d_hits["sd"],
            "ci95_lo": -d_hits["ci95_hi"],
            "ci95_hi": -d_hits["ci95_lo"],
            "p_two_sided_sign_tail": d_hits["p_two_sided_sign_tail"],
            "valid_draws": d_hits["valid_draws"],
        },
        "joint_minus_conf_ap_pp": d_ap,
        "low_entropy_minus_conf_recall_pp": d_ent,
        "conf_recall_pp_ci": summarize(conf_rec_draws),
        "joint_recall_pp_ci": summarize(joint_rec_draws),
        "bootstrap_queue_size_mean": float(np.mean(q_sizes)),
        "bootstrap_regressions_mean": float(np.mean(r_counts)),
    }


def analyze_p1(root: Path = ROOT, draws: int = DRAWS_DEFAULT, seed: int = SEED_DEFAULT) -> Dict[str, Any]:
    """Run complete P1 analysis and return machine-readable dictionary."""
    records, repro = load_aligned_small_medium(root)
    q_rows = [r for r in records if r["disagree"]]
    k = repro["k"]
    y_q = np.array([r["regression"] for r in q_rows], dtype=int)
    s_conf = np.array([r["small_conf"] for r in q_rows], dtype=float)
    s_joint = np.array([r["joint_t4"] for r in q_rows], dtype=float)
    s_ent = np.array([r["low_entropy"] for r in q_rows], dtype=float)
    s_drop = np.array([r["conf_drop"] for r in q_rows], dtype=float)
    units_q = [r["unit"] for r in q_rows]

    w_conf = tie_weights(s_conf, k)
    w_joint = tie_weights(s_joint, k)
    w_ent = tie_weights(s_ent, k)
    w_drop = tie_weights(s_drop, k)

    # Boundary tie diagnostics
    ties = {
        "conf": boundary_tie_summary(s_conf, y_q, k),
        "joint_t4": boundary_tie_summary(s_joint, y_q, k),
        "low_entropy": boundary_tie_summary(s_ent, y_q, k),
        "conf_drop": boundary_tie_summary(s_drop, y_q, k),
    }

    # Primary uniform-tie overlap + deterministic tie-break sensitivity (ascending unit ID)
    overlap_uniform = overlap_decomposition(w_conf, w_joint, y_q)
    w_conf_det = deterministic_topk_mask(s_conf, k, units_q)
    w_joint_det = deterministic_topk_mask(s_joint, k, units_q)
    overlap_det_asc = overlap_decomposition(w_conf_det, w_joint_det, y_q)
    w_conf_det_desc = deterministic_topk_mask(s_conf, k, [-u for u in units_q])
    w_joint_det_desc = deterministic_topk_mask(s_joint, k, [-u for u in units_q])
    overlap_det_desc = overlap_decomposition(w_conf_det_desc, w_joint_det_desc, y_q)

    # Also compute full queue slot allocation (regressions / recoveries / double failures) for conf vs joint
    slot_alloc = {}
    for name, w in [("conf", w_conf), ("joint_t4", w_joint), ("low_entropy", w_ent), ("conf_drop", w_drop)]:
        reg_h = float(np.sum(w * np.array([r["regression"] for r in q_rows])))
        fix_h = float(np.sum(w * np.array([r["recovery"] for r in q_rows])))
        dbl_h = float(np.sum(w * np.array([r["double_failure"] for r in q_rows])))
        td2b_h = float(np.sum(w * np.array([r["layout"] == "ID_CARD_TD2_B" for r in q_rows])))
        out_h = float(np.sum(w * np.array([r["outside"] for r in q_rows])))
        slot_alloc[name] = {
            "k": k,
            "regressions_hit": reg_h,
            "recoveries_slot": fix_h,
            "double_failures_slot": dbl_h,
            "id_td2_b_slots": td2b_h,
            "outside_slots": out_h,
            "ap": float(expected_ap(y_q, tie_rank({"conf": s_conf, "joint_t4": s_joint, "low_entropy": s_ent, "conf_drop": s_drop}[name]))),
        }

    # Per-layout contribution breakdown (additive decomposition of total 83 regressions and +16 hit gap!)
    layouts_sorted = sorted({r["layout"] for r in records})
    by_layout = []
    for lay in layouts_sorted:
        lay_all = [r for r in records if r["layout"] == lay]
        lay_q_idx = [j for j, r in enumerate(q_rows) if r["layout"] == lay]
        lay_r_idx = [j for j in lay_q_idx if q_rows[j]["regression"] == 1]
        lay_reg_scenes = {q_rows[j]["scene"] for j in lay_r_idx}
        wc_r = w_conf[lay_r_idx] if lay_r_idx else np.array([])
        wj_r = w_joint[lay_r_idx] if lay_r_idx else np.array([])
        both = float(np.sum(wc_r * wj_r))
        c_only = float(np.sum(wc_r * (1.0 - wj_r)))
        j_only = float(np.sum((1.0 - wc_r) * wj_r))
        neither = float(np.sum((1.0 - wc_r) * (1.0 - wj_r)))
        by_layout.append({
            "layout": lay,
            "n_fields": len(lay_all),
            "small_correct": sum(r["small_ok"] for r in lay_all),
            "medium_correct": sum(r["medium_ok"] for r in lay_all),
            "changes": len(lay_q_idx),
            "regressions": len(lay_r_idx),
            "recoveries": sum(q_rows[j]["recovery"] for j in lay_q_idx),
            "double_failures": sum(q_rows[j]["double_failure"] for j in lay_q_idx),
            "event_scenes": len(lay_reg_scenes),
            "conf_slots": float(w_conf[lay_q_idx].sum()) if lay_q_idx else 0.0,
            "joint_slots": float(w_joint[lay_q_idx].sum()) if lay_q_idx else 0.0,
            "conf_hits": float(wc_r.sum()),
            "joint_hits": float(wj_r.sum()),
            "both_hit": both,
            "conf_only": c_only,
            "joint_only": j_only,
            "both_miss": neither,
            "net_conf_minus_joint_hits": float(wc_r.sum() - wj_r.sum()),
            "net_conf_minus_joint_recall_pp": float(100.0 * (wc_r.sum() - wj_r.sum()) / 83.0),
        })
    assert math.isclose(sum(x["net_conf_minus_joint_hits"] for x in by_layout), 16.0, abs_tol=1e-9)

    # Scene-level structure & contribution
    scene_to_fields: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in records:
        scene_to_fields[r["scene"]].append(r)

    scene_q_map: Dict[str, List[int]] = defaultdict(list)
    for j, r in enumerate(q_rows):
        scene_q_map[r["scene"]].append(j)

    event_scene_rows = []
    for sc, idxs in sorted(scene_q_map.items()):
        r_idxs = [j for j in idxs if q_rows[j]["regression"] == 1]
        if not r_idxs:
            continue
        wc_r = w_conf[r_idxs]
        wj_r = w_joint[r_idxs]
        lays_all = sorted({r["layout"] for r in scene_to_fields[sc]})
        lays_reg = sorted({q_rows[j]["layout"] for j in r_idxs})
        event_scene_rows.append({
            "scene_hash_prefix": sc[:12],
            "scene_group": q_rows[r_idxs[0]]["scene_group"],
            "fields_in_scene": len(scene_to_fields[sc]),
            "layouts_in_scene": lays_all,
            "cross_layout_scene": len(lays_all) > 1,
            "changes_in_scene": len(idxs),
            "regressions_in_scene": len(r_idxs),
            "regression_layouts": lays_reg,
            "conf_hits": float(wc_r.sum()),
            "joint_hits": float(wj_r.sum()),
            "both_hit": float(np.sum(wc_r * wj_r)),
            "conf_only": float(np.sum(wc_r * (1.0 - wj_r))),
            "joint_only": float(np.sum((1.0 - wc_r) * wj_r)),
            "both_miss": float(np.sum((1.0 - wc_r) * (1.0 - wj_r))),
            "net_conf_minus_joint": float(wc_r.sum() - wj_r.sum()),
        })

    # Scene concentration stats (effective number of scenes = (sum c)^2 / sum(c^2))
    reg_per_scene = np.array([x["regressions_in_scene"] for x in event_scene_rows], dtype=float)
    eff_event_scenes = float(reg_per_scene.sum() ** 2 / np.sum(reg_per_scene ** 2))
    scene_structure = {
        "total_distinct_scenes": len(scene_to_fields),
        "multi_field_scenes_total": sum(1 for v in scene_to_fields.values() if len(v) > 1),
        "multi_layout_scenes_total": sum(1 for v in scene_to_fields.values() if len({r["layout"] for r in v}) > 1),
        "queue_scenes": len(scene_q_map),
        "event_scenes": len(event_scene_rows),
        "effective_event_scenes": eff_event_scenes,
        "event_scenes_with_multi_regressions": sum(1 for x in event_scene_rows if x["regressions_in_scene"] > 1),
        "event_scenes_spanning_multi_layouts": sum(1 for x in event_scene_rows if x["cross_layout_scene"]),
        "event_scenes_favoring_conf": sum(1 for x in event_scene_rows if x["net_conf_minus_joint"] > 1e-9),
        "event_scenes_favoring_joint": sum(1 for x in event_scene_rows if x["net_conf_minus_joint"] < -1e-9),
        "event_scenes_tied": sum(1 for x in event_scene_rows if abs(x["net_conf_minus_joint"]) <= 1e-9),
    }

    # Whole-scene paired cluster bootstrap under BOTH equal-budget rules
    boot_pct20 = scene_cluster_bootstrap(records, budget_mode="pct20", draws=draws, seed=seed)
    boot_fixed68 = scene_cluster_bootstrap(records, budget_mode="fixed_k", fixed_k=k, draws=draws, seed=seed + 1)

    return {
        "reproduction_receipt": repro,
        "boundary_ties": ties,
        "overlap_uniform_tie": overlap_uniform,
        "overlap_deterministic_asc_unit": overlap_det_asc,
        "overlap_deterministic_desc_unit": overlap_det_desc,
        "slot_allocation_at_k68": slot_alloc,
        "scene_structure": scene_structure,
        "by_layout": by_layout,
        "bootstrap_scene_pct20": boot_pct20,
        "bootstrap_scene_fixed_k68": boot_fixed68,
        "event_scenes_detail": event_scene_rows,
    }


def main() -> None:
    out_dir = ROOT / "antigravity_factorial" / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    res = analyze_p1(ROOT, draws=DRAWS_DEFAULT, seed=SEED_DEFAULT)

    (out_dir / "p1_paired_hits.json").write_text(
        json.dumps(res, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )

    # Export clean CSVs for layout contribution & event-scene contribution
    with (out_dir / "p1_by_layout.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = list(res["by_layout"][0].keys())
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(res["by_layout"])

    with (out_dir / "p1_event_scenes.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = list(res["event_scenes_detail"][0].keys())
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for row in res["event_scenes_detail"]:
            flat = dict(row)
            flat["layouts_in_scene"] = ";".join(row["layouts_in_scene"])
            flat["regression_layouts"] = ";".join(row["regression_layouts"])
            w.writerow(flat)

    # Concise console summary
    ov = res["overlap_uniform_tie"]
    sc = res["scene_structure"]
    b20 = res["bootstrap_scene_pct20"]
    bf68 = res["bootstrap_scene_fixed_k68"]
    print("=== P1 REPRODUCTION RECEIPT ===")
    print(json.dumps(res["reproduction_receipt"], indent=2))
    print("\n=== P1 BOUNDARY TIES ===")
    print(json.dumps(res["boundary_ties"], indent=2))
    print("\n=== P1 OVERLAP (UNIFORM TIE) ===")
    print(json.dumps(ov, indent=2))
    print("\n=== P1 OVERLAP (DETERMINISTIC ASC / DESC) ===")
    print("  ASC :", {k: res["overlap_deterministic_asc_unit"][k] for k in ("both_hit", "conf_only", "joint_only", "both_miss")})
    print("  DESC:", {k: res["overlap_deterministic_desc_unit"][k] for k in ("both_hit", "conf_only", "joint_only", "both_miss")})
    print("\n=== P1 SLOT ALLOCATION AT k=68 ===")
    print(json.dumps(res["slot_allocation_at_k68"], indent=2))
    print("\n=== P1 SCENE STRUCTURE ===")
    print(json.dumps(sc, indent=2))
    print("\n=== P1 BOOTSTRAP (WHOLE-SCENE, 20% EQUAL BUDGET, B=10000) ===")
    print("  Joint - Conf recall (pp):", b20["point"]["joint_minus_conf_recall_pp"], b20["joint_minus_conf_recall_pp"])
    print("  Conf - Joint recall (pp):", b20["point"]["conf_minus_joint_recall_pp"], b20["conf_minus_joint_recall_pp"])
    print("  Conf - Joint hits       :", b20["point"]["conf_minus_joint_hits"], b20["conf_minus_joint_hits"])
    print("  Joint - Conf AP (pp)    :", b20["point"]["joint_minus_conf_ap_pp"], b20["joint_minus_conf_ap_pp"])
    print("  LowEnt - Conf rec (pp)  :", b20["point"]["low_entropy_minus_conf_recall_pp"], b20["low_entropy_minus_conf_recall_pp"])
    print("\n=== P1 BOOTSTRAP (WHOLE-SCENE, FIXED k=68, B=10000) ===")
    print("  Conf - Joint recall (pp):", bf68["point"]["conf_minus_joint_recall_pp"], bf68["conf_minus_joint_recall_pp"])
    print("  Conf - Joint hits       :", bf68["point"]["conf_minus_joint_hits"], bf68["conf_minus_joint_hits"])
    print("\n=== P1 BY LAYOUT ===")
    for row in res["by_layout"]:
        print(
            f"  {row['layout']:<15} | Q={row['changes']:>3} R={row['regressions']:>2} sc={row['event_scenes']:>2} | "
            f"slots C={row['conf_slots']:>5.1f} J={row['joint_slots']:>5.1f} | "
            f"hits C={row['conf_hits']:>4.1f} J={row['joint_hits']:>4.1f} | "
            f"both={row['both_hit']:>4.1f} C_only={row['conf_only']:>4.1f} J_only={row['joint_only']:>4.1f} miss={row['both_miss']:>4.1f} | "
            f"net={row['net_conf_minus_joint_hits']:>+5.1f}"
        )


if __name__ == "__main__":
    main()
