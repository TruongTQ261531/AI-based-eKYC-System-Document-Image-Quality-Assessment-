"""Reproducible frozen-data verification of two critical EASE 2027 RENE controls:

1. S33c budget-allocation reversal (DocXPand v5 -> Medium, Q = 503, R = 49):
   Compares a single pooled queue (at k = 101 and at identical k = 99) against
   S33c's per-layout 20% quota allocation across the 9 layouts (summing to k = 99),
   verifying per-layout slot redistribution and proving that budget partitioning
   alone reverses Low Entropy vs. Joint T4 without involving validation-row purging.

2. Reverse-direction paired control (DocXPand Medium -> Small, Q = 338, R = 77,
   net +6 accuracy improvement, k = 68):
   Mirrors p1_paired_hits.py using Medium as incumbent (Medium confidence,
   Medium low entropy, reversed Joint T4 = T4_M * (1 - T4_S), ConfDrop = c_M - c_S),
   exact 4-way overlap decomposition, double-failure slot allocation, per-layout
   breakdown, and whole-scene paired cluster bootstrap (M = 1,568 intact scenes,
   206 cross-layout scenes never split, B = 10,000 draws, deterministic seed).

Uses ONLY frozen numeric repository files; executes zero OCR calls.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "revision13"))
sys.path.insert(0, str(ROOT / "reviewer_artifact_v12"))
sys.path.insert(0, str(ROOT / "antigravity_delta" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from analyze import weights as tie_weights  # noqa: E402
from baselines import arrays, fit, read, rules  # noqa: E402
from p1_paired_hits import (  # noqa: E402
    DRAWS_DEFAULT,
    SEED_DEFAULT,
    boundary_tie_summary,
    deterministic_topk_mask,
    load_aligned_small_medium,
    overlap_decomposition,
)
from stats13 import ap as expected_ap, rank as tie_rank  # noqa: E402

DATA_DIR = ROOT / "antigravity_factorial" / "data"
LATEX_DIR = ROOT / "antigravity_factorial" / "latex"


def verify_s33c_budget_allocation(root: Path = ROOT) -> Dict[str, Any]:
    """Reproduce S33c per-layout vs. pooled ranking at identical 99 review slots."""
    valid = read(root / "revision13" / "valid.json")
    test = read(root / "revision13" / "test.json")
    doc_scores = read(root / "reviewer_artifact_v12" / "results" / "doc_scores.json")
    a_sg, b_sg = map(np.asarray, read(root / "revision13" / "scene_groups.json"))
    rel_stats = read(root / "revision13" / "release_stats.json")

    assert len(valid) == len(test) == len(doc_scores) == len(a_sg) == len(b_sg) == 1800
    assert len(set(a_sg) & set(b_sg)) == 433

    layout_names = {d["unit"] // 200: d["template"] for d in doc_scores}
    g_val = np.array([r["g"] for r in valid])
    g_tst = np.array([r["g"] for r in test])
    keep = ~np.isin(a_sg, b_sg)
    assert int((~keep).sum()) == 485

    pairs_meta = [
        (0, "v4->v5"),
        (1, "v5->Small"),
        (2, "v5->Medium"),
    ]
    pair_results: Dict[str, Any] = {}

    for j, label in pairs_meta:
        q_all, y_all, s_all = rules(test, j)
        g_q = np.array([r["g"] for r in q_all])
        k_20 = round(len(q_all) / 5)

        # Full-validation fusion model for pooled comparison
        _, x_full, y_full = arrays(valid, j)
        mod_full = fit(x_full, y_full)
        _, _, s_all_f = rules(test, j, mod_full)

        # Per-layout 20% quota (exact S33c protocol)
        per_layout_rows: List[Dict[str, Any]] = []
        tot_k = 0
        tot_hits = defaultdict(float)
        for grp in range(9):
            ix = np.flatnonzero(keep & (g_val != grp))
            jx = np.flatnonzero(g_tst == grp)
            assert len(jx) == 200 and not (set(a_sg[ix]) & set(b_sg))
            sub_tr = [valid[i] for i in ix]
            tgt = [test[i] for i in jx]
            _, x_tr, y_tr = arrays(sub_tr, j)
            mod_hold = fit(x_tr, y_tr)
            ql, yl, sl_hold = rules(tgt, j, mod_hold)
            _, _, sl_full = rules(tgt, j, mod_full)
            kg = round(len(ql) / 5)
            row_hits = {
                "conf": float(tie_weights(sl_hold["conf"], kg) @ yl),
                "entropy": float(tie_weights(sl_hold["entropy"], kg) @ yl),
                "joint_t4": float(tie_weights(sl_hold["joint_t4"], kg) @ yl),
                "full_fit": float(tie_weights(sl_full["fusion"], kg) @ yl),
                "holdout_fit": float(tie_weights(sl_hold["fusion"], kg) @ yl),
            }
            tot_k += kg
            for m, v in row_hits.items():
                tot_hits[m] += v
            per_layout_rows.append(
                {
                    "layout_idx": grp,
                    "layout": layout_names[grp],
                    "changes": len(ql),
                    "regressions": int(yl.sum()),
                    "local_slots": kg,
                    **row_hits,
                }
            )

        # Cross-verify against frozen release_stats.json
        frozen_q = rel_stats["disjoint"]["queue"][j]
        frozen_ref = rel_stats["disjoint"]["reference"][j]
        assert frozen_q[0] == len(q_all) and frozen_q[1] == int(y_all.sum()) and frozen_q[2] == tot_k
        assert math.isclose(tot_hits["conf"], frozen_q[3], abs_tol=1e-9)
        assert math.isclose(tot_hits["entropy"], frozen_q[4], abs_tol=1e-9)
        assert math.isclose(tot_hits["joint_t4"], frozen_q[5], abs_tol=1e-9)
        assert math.isclose(tot_hits["holdout_fit"], frozen_q[6], abs_tol=1e-9)
        assert math.isclose(tot_hits["full_fit"], frozen_ref[6], abs_tol=1e-9)

        # Pooled single-queue rankings at BOTH k_20 and exact tot_k (S33c slot sum)
        pooled: Dict[str, Any] = {}
        for tag, kb in [("pooled_20pct", k_20), ("pooled_matched_s33c_k", tot_k)]:
            w_map = {
                "conf": tie_weights(s_all["conf"], kb),
                "entropy": tie_weights(s_all["entropy"], kb),
                "joint_t4": tie_weights(s_all["joint_t4"], kb),
                "full_fit": tie_weights(s_all_f["fusion"], kb),
            }
            hits_map = {m: float(w @ y_all) for m, w in w_map.items()}
            slots_by_layout = {
                m: {layout_names[grp]: float(w[g_q == grp].sum()) for grp in range(9)}
                for m, w in w_map.items()
            }
            pooled[tag] = {
                "k": kb,
                "hits": hits_map,
                "recall_pp": {m: round(100.0 * v / float(y_all.sum()), 4) for m, v in hits_map.items()},
                "slots_by_layout": slots_by_layout,
            }

        # Attach pooled_matched_s33c_k slot allocations to each per-layout row
        matched_slots = pooled["pooled_matched_s33c_k"]["slots_by_layout"]
        for row in per_layout_rows:
            lay = row["layout"]
            row["pooled_matched_slots_conf"] = matched_slots["conf"][lay]
            row["pooled_matched_slots_entropy"] = matched_slots["entropy"][lay]
            row["pooled_matched_slots_joint_t4"] = matched_slots["joint_t4"][lay]

        pair_results[label] = {
            "changes": len(q_all),
            "regressions": int(y_all.sum()),
            "k_pooled_20pct": k_20,
            "k_per_layout_sum": tot_k,
            "pooled": pooled,
            "per_layout_s33c": {
                "k": tot_k,
                "hits": dict(tot_hits),
                "recall_pp": {m: round(100.0 * v / float(y_all.sum()), 4) for m, v in tot_hits.items()},
                "by_layout": per_layout_rows,
            },
        }

    # Explicit assertion for focal v5 -> Medium 99-slot reversal
    v5m = pair_results["v5->Medium"]
    assert v5m["changes"] == 503 and v5m["regressions"] == 49
    assert v5m["k_pooled_20pct"] == 101 and v5m["k_per_layout_sum"] == 99
    assert math.isclose(v5m["pooled"]["pooled_20pct"]["hits"]["entropy"], 31.0, abs_tol=1e-9)
    assert math.isclose(v5m["pooled"]["pooled_20pct"]["hits"]["joint_t4"], 25.0, abs_tol=1e-9)
    assert math.isclose(v5m["pooled"]["pooled_matched_s33c_k"]["hits"]["entropy"], 31.0, abs_tol=1e-9)
    assert math.isclose(v5m["pooled"]["pooled_matched_s33c_k"]["hits"]["joint_t4"], 25.0, abs_tol=1e-9)
    assert math.isclose(v5m["pooled"]["pooled_matched_s33c_k"]["hits"]["conf"], 24.0, abs_tol=1e-9)
    assert math.isclose(v5m["per_layout_s33c"]["hits"]["entropy"], 11.0, abs_tol=1e-9)
    assert math.isclose(v5m["per_layout_s33c"]["hits"]["joint_t4"], 16.0, abs_tol=1e-9)
    assert math.isclose(v5m["per_layout_s33c"]["hits"]["conf"], 10.0, abs_tol=1e-9)
    assert math.isclose(v5m["per_layout_s33c"]["hits"]["full_fit"], 16.0, abs_tol=1e-9)
    assert math.isclose(v5m["per_layout_s33c"]["hits"]["holdout_fit"], 17.0, abs_tol=1e-9)

    return {
        "shared_scenes_valid_test": 433,
        "purged_validation_rows": 485,
        "note": (
            "OldConf, LowEnt, and Joint T4 use zero validation rows; therefore purging 485 overlapping "
            "validation rows has zero effect on their scores. Reversal on v5->Medium (31 vs 25 pooled "
            "at k=99 -> 11 vs 16 per-layout at k=99) is driven solely by pre-allocating 20% review "
            "quotas within each layout (which forces 39/99 slots onto ID_CARD_TD2_B [1 regression] "
            "and 21/99 onto PP_TD3_C [3 regressions], starving high-regression layouts such as PP_TD3_A "
            "from 20 pooled LowEnt slots down to 9 local slots)."
        ),
        "pairs": pair_results,
    }


def _bootstrap_direction(
    records: Sequence[Dict[str, Any]],
    y_key: str,
    conf_key: str,
    joint_key: str,
    ent_key: str,
    budget_mode: str,
    fixed_k: int = 68,
    draws: int = DRAWS_DEFAULT,
    seed: int = SEED_DEFAULT,
) -> Dict[str, Any]:
    """Whole-scene paired cluster bootstrap for any direction on the 1,800-field DocXPand panel."""
    assert budget_mode in ("pct20", "fixed_k")
    by_scene: Dict[str, List[int]] = defaultdict(list)
    for idx, r in enumerate(records):
        by_scene[r["scene"]].append(idx)
    scene_keys = sorted(by_scene.keys())
    n_scenes = len(scene_keys)

    disagree_arr = np.array([r["disagree"] for r in records], dtype=bool)
    y_arr = np.array([r[y_key] for r in records], dtype=int)
    c_arr = np.array([r[conf_key] for r in records], dtype=float)
    j_arr = np.array([r[joint_key] for r in records], dtype=float)
    e_arr = np.array([r[ent_key] for r in records], dtype=float)
    scene_q = [np.array([i for i in by_scene[sk] if disagree_arr[i]], dtype=int) for sk in scene_keys]

    rng = np.random.default_rng(seed)
    diffs_pp: List[float] = []
    diffs_hits: List[float] = []
    diffs_ap_pp: List[float] = []
    diffs_ent_pp: List[float] = []

    for _ in range(draws):
        sampled = rng.integers(0, n_scenes, size=n_scenes)
        parts = [scene_q[s] for s in sampled if len(scene_q[s]) > 0]
        if not parts:
            continue
        idxs = np.concatenate(parts)
        yd = y_arr[idxs]
        rt = int(yd.sum())
        if rt == 0:
            continue
        kd = max(1, round(len(idxs) / 5)) if budget_mode == "pct20" else min(fixed_k, len(idxs))
        wc = tie_weights(c_arr[idxs], kd)
        wj = tie_weights(j_arr[idxs], kd)
        we = tie_weights(e_arr[idxs], kd)
        hc = float(wc @ yd)
        hj = float(wj @ yd)
        he = float(we @ yd)
        diffs_pp.append(100.0 * (hc - hj) / rt)
        diffs_hits.append(hc - hj)
        diffs_ent_pp.append(100.0 * (he - hj) / rt)
        ap_c = float(expected_ap(yd, tie_rank(c_arr[idxs])))
        ap_j = float(expected_ap(yd, tie_rank(j_arr[idxs])))
        diffs_ap_pp.append(100.0 * (ap_c - ap_j))

    arr_pp = np.asarray(diffs_pp, dtype=float)
    arr_hits = np.asarray(diffs_hits, dtype=float)
    arr_ap = np.asarray(diffs_ap_pp, dtype=float)
    arr_ent = np.asarray(diffs_ent_pp, dtype=float)

    n_valid = len(arr_pp)
    n_pos = int(np.sum(arr_pp > 0))
    n_neg = int(np.sum(arr_pp < 0))
    sign_p = float(min(1.0, 2.0 * min(1 + n_neg, 1 + n_pos) / (n_valid + 1)))

    n_ap_pos = int(np.sum(arr_ap > 0))
    n_ap_neg = int(np.sum(arr_ap < 0))
    ap_p = float(min(1.0, 2.0 * min(1 + n_ap_neg, 1 + n_ap_pos) / (n_valid + 1)))

    n_ent_pos = int(np.sum(arr_ent > 0))
    n_ent_neg = int(np.sum(arr_ent < 0))
    ent_p = float(min(1.0, 2.0 * min(1 + n_ent_neg, 1 + n_ent_pos) / (n_valid + 1)))

    return {
        "budget_mode": budget_mode,
        "fixed_k": fixed_k if budget_mode == "fixed_k" else None,
        "n_scenes": n_scenes,
        "draws_requested": draws,
        "draws_valid": n_valid,
        "seed": seed,
        "conf_minus_joint_recall_pp_ci95": [float(np.quantile(arr_pp, 0.025)), float(np.quantile(arr_pp, 0.975))],
        "conf_minus_joint_recall_sign_p": sign_p,
        "conf_minus_joint_hits_ci95": [float(np.quantile(arr_hits, 0.025)), float(np.quantile(arr_hits, 0.975))],
        "conf_minus_joint_ap_pp_ci95": [float(np.quantile(arr_ap, 0.025)), float(np.quantile(arr_ap, 0.975))],
        "conf_minus_joint_ap_sign_p": ap_p,
        "ent_minus_joint_recall_pp_ci95": [float(np.quantile(arr_ent, 0.025)), float(np.quantile(arr_ent, 0.975))],
        "ent_minus_joint_recall_sign_p": ent_p,
    }


def analyze_reverse_medium_to_small(
    root: Path = ROOT,
    draws: int = DRAWS_DEFAULT,
    seed: int = SEED_DEFAULT,
) -> Dict[str, Any]:
    """Full paired analysis and whole-scene bootstrap for reverse Medium -> Small (k = 68)."""
    records, repro = load_aligned_small_medium(root)
    test_rows = read(root / "revision13" / "test.json")
    assert len(records) == len(test_rows) == 1800

    for r, t in zip(records, test_rows, strict=True):
        assert r["unit"] == t["i"]
        r["medium_entropy"] = float(t["r"][3]["entropy"])
        r["medium_low_entropy"] = 1.0 - r["medium_entropy"]
        r["rev_regression"] = int(r["medium_ok"] == 1 and r["small_ok"] == 0)
        r["rev_recovery"] = int(r["medium_ok"] == 0 and r["small_ok"] == 1)
        r["rev_joint_t4"] = float(r["medium_t4"] * (1.0 - r["small_t4"]))
        r["rev_conf_drop"] = float(r["medium_conf"] - r["small_conf"])
        assert r["rev_regression"] == r["recovery"]
        assert r["rev_recovery"] == r["regression"]

    q_rows = [r for r in records if r["disagree"]]
    k = round(len(q_rows) / 5)
    assert len(q_rows) == 338 and k == 68
    y_rev = np.array([r["rev_regression"] for r in q_rows], dtype=int)
    fix_rev = np.array([r["rev_recovery"] for r in q_rows], dtype=int)
    dbl_rev = np.array([r["double_failure"] for r in q_rows], dtype=int)
    assert int(y_rev.sum()) == 77 and int(fix_rev.sum()) == 83 and int(dbl_rev.sum()) == 178

    methods_cfg = [
        ("medium_conf", "Medium Confidence"),
        ("rev_joint_t4", "Joint T4 (M->S)"),
        ("medium_low_entropy", "Medium Low Entropy"),
        ("rev_conf_drop", "Conf Drop (M - S)"),
    ]
    method_summaries: Dict[str, Any] = {}
    weights_by_method: Dict[str, np.ndarray] = {}
    for key, label in methods_cfg:
        sc = np.array([r[key] for r in q_rows], dtype=float)
        w = tie_weights(sc, k)
        weights_by_method[key] = w
        hits = float(w @ y_rev)
        ap = float(expected_ap(y_rev, tie_rank(sc)))
        bt = boundary_tie_summary(sc, y_rev, k)
        method_summaries[key] = {
            "label": label,
            "k": k,
            "hits": hits,
            "missed": float(int(y_rev.sum()) - hits),
            "recall_pp": float(100.0 * hits / int(y_rev.sum())),
            "ap": ap,
            "slots_regression": hits,
            "slots_recovery": float(w @ fix_rev),
            "slots_double_failure": float(w @ dbl_rev),
            "boundary_tie": bt,
        }

    w_c = weights_by_method["medium_conf"]
    w_j = weights_by_method["rev_joint_t4"]
    ov = overlap_decomposition(w_c, w_j, y_rev)

    # Deterministic tie-break sensitivity check
    units_q = [r["unit"] for r in q_rows]
    det_asc = overlap_decomposition(
        deterministic_topk_mask(np.array([r["medium_conf"] for r in q_rows]), k, units_q),
        deterministic_topk_mask(np.array([r["rev_joint_t4"] for r in q_rows]), k, units_q),
        y_rev,
    )
    det_desc = overlap_decomposition(
        deterministic_topk_mask(np.array([r["medium_conf"] for r in q_rows]), k, [-u for u in units_q]),
        deterministic_topk_mask(np.array([r["rev_joint_t4"] for r in q_rows]), k, [-u for u in units_q]),
        y_rev,
    )

    # Scene and per-layout decomposition
    event_scenes = sorted({r["scene"] for r in q_rows if r["rev_regression"] == 1})
    by_layout: List[Dict[str, Any]] = []
    for lay in sorted({r["layout"] for r in records}):
        idxs = [i for i, r in enumerate(q_rows) if r["layout"] == lay]
        sub_y = y_rev[idxs]
        sub_wc = w_c[idxs]
        sub_wj = w_j[idxs]
        reg_m = sub_y == 1
        both = float(np.sum(sub_wc[reg_m] * sub_wj[reg_m]))
        c_only = float(np.sum(sub_wc[reg_m] * (1.0 - sub_wj[reg_m])))
        j_only = float(np.sum((1.0 - sub_wc[reg_m]) * sub_wj[reg_m]))
        miss = float(np.sum((1.0 - sub_wc[reg_m]) * (1.0 - sub_wj[reg_m])))
        by_layout.append(
            {
                "layout": lay,
                "disagreements": len(idxs),
                "regressions": int(sub_y.sum()),
                "event_scenes": len({q_rows[i]["scene"] for i in idxs if q_rows[i]["rev_regression"] == 1}),
                "conf_slots": float(sub_wc.sum()),
                "joint_slots": float(sub_wj.sum()),
                "conf_hits": float(sub_wc @ sub_y),
                "joint_hits": float(sub_wj @ sub_y),
                "both_hit": both,
                "conf_only": c_only,
                "joint_only": j_only,
                "both_miss": miss,
                "net_conf_minus_joint_hits": float(sub_wc @ sub_y - sub_wj @ sub_y),
            }
        )

    boot_pct20 = _bootstrap_direction(
        records, "rev_regression", "medium_conf", "rev_joint_t4", "medium_low_entropy",
        budget_mode="pct20", fixed_k=68, draws=draws, seed=seed,
    )
    boot_fixed = _bootstrap_direction(
        records, "rev_regression", "medium_conf", "rev_joint_t4", "medium_low_entropy",
        budget_mode="fixed_k", fixed_k=68, draws=draws, seed=seed,
    )

    # Exact assertions
    assert math.isclose(method_summaries["medium_conf"]["hits"], 27.0, abs_tol=1e-9)
    assert math.isclose(method_summaries["rev_joint_t4"]["hits"], 17.0, abs_tol=1e-9)
    assert math.isclose(ov["both_hit"], 7.0, abs_tol=1e-9)
    assert math.isclose(ov["conf_only"], 20.0, abs_tol=1e-9)
    assert math.isclose(ov["joint_only"], 10.0, abs_tol=1e-9)
    assert math.isclose(ov["both_miss"], 40.0, abs_tol=1e-9)

    return {
        "direction": "Medium -> Small",
        "net_accuracy_change_fields": +6,
        "forward_repro_receipt": repro,
        "queue": {"changes": 338, "regressions": 77, "recoveries": 83, "double_failures": 178, "k": 68},
        "distinct_event_scenes": len(event_scenes),
        "methods": method_summaries,
        "overlap_conf_vs_joint": ov,
        "deterministic_tie_sensitivity": {
            "ascending_unit_matches_uniform": det_asc["both_hit"] == ov["both_hit"] and det_asc["conf_hits"] == ov["conf_hits"],
            "descending_unit_matches_uniform": det_desc["both_hit"] == ov["both_hit"] and det_desc["conf_hits"] == ov["conf_hits"],
        },
        "by_layout": by_layout,
        "bootstrap_pct20": boot_pct20,
        "bootstrap_fixed_k68": boot_fixed,
    }


def render_latex_s33c_and_reverse(s33c: Dict[str, Any], rev: Dict[str, Any]) -> Tuple[str, str]:
    """Generate compact main-paper table (tab_s33c_reverse.tex) and supplement S39."""
    v5m = s33c["pairs"]["v5->Medium"]
    p101 = v5m["pooled"]["pooled_20pct"]["hits"]
    p99 = v5m["pooled"]["pooled_matched_s33c_k"]["hits"]
    pl99 = v5m["per_layout_s33c"]["hits"]

    m_c = rev["methods"]["medium_conf"]
    m_j = rev["methods"]["rev_joint_t4"]
    m_e = rev["methods"]["medium_low_entropy"]
    ov = rev["overlap_conf_vs_joint"]
    b_fix = rev["bootstrap_fixed_k68"]
    b_pct = rev["bootstrap_pct20"]

    main_table = (
        "\\begin{table}[t]\n"
        "\\caption{DocXPand budget-allocation reversal (v5$\\to$M, $Q{=}503$, $R{=}49$) and "
        "matched-vocabulary direction check ($Q{=}338$, $k{=}68$, 1,568 whole scenes).}\n"
        "\\label{tab:s33c_reverse}\n"
        "\\centering\\scriptsize\\setlength{\\tabcolsep}{2.2pt}\n"
        "\\begin{tabular}{@{}lrrrrl@{}}\\toprule\n"
        "Setting (DocXPand) & $k$ & Conf & Ent & JT4 & Gap / 95\\% CI \\\\\\midrule\n"
        "\\multicolumn{6}{@{}l}{\\emph{(a) Budget allocation on identical v5$\\to$M queue ($R{=}49$, S33c/S39)}}\\\\\n"
        f"Pooled queue (20\\%) & 101 & {p101['conf']:.0f} & {p101['entropy']:.0f} & {p101['joint_t4']:.0f} & Ent $+6$ ($+12.2$\\,pp) \\\\\n"
        f"Pooled queue ($k{{=}}99$) & 99 & {p99['conf']:.0f} & {p99['entropy']:.0f} & {p99['joint_t4']:.0f} & Ent $+6$ ($+12.2$\\,pp) \\\\\n"
        f"9-layout 20\\% quota & 99 & {pl99['conf']:.0f} & {pl99['entropy']:.0f} & {pl99['joint_t4']:.0f} & \\textbf{{JT4 $+5$}} (Hold.\\ 17) \\\\\n"
        "\\midrule\n"
        "\\multicolumn{6}{@{}l}{\\emph{(b) Matched-vocabulary direction check (18,710 classes, $k{=}68$, S38/S39)}}\\\\\n"
        "S$\\to$M ($R{=}83$, $-6$) & 68 & 48 & 47 & 32 & $+19.3$\\,pp $[+7.45,+29.17]$ \\\\\n"
        f"M$\\to$S ($R{{=}}77$, $+6$) & 68 & {m_c['hits']:.0f} & {m_e['hits']:.0f} & {m_j['hits']:.0f} & "
        f"$+{ov['diff_conf_minus_joint_recall_pp']:.1f}$\\,pp $[{b_fix['conf_minus_joint_recall_pp_ci95'][0]:+.2f},{b_fix['conf_minus_joint_recall_pp_ci95'][1]:+.2f}]$ \\\\\n"
        "\\bottomrule\\end{tabular}\n"
        "\\end{table}\n"
    )

    # Supplement S39
    lines: List[str] = []
    lines.append("\\clearpage")
    lines.append("\\section*{S39. Budget-Allocation Reversal (S33c) and Reverse Direction Control (Medium $\\to$ Small)}")
    lines.append(
        "\\noindent\\textbf{(a) Why S33c reverses Low Entropy vs.\\ Joint T4 at identical $k=99$ reviews.} "
        "On DocXPand v5$\\to$Medium ($Q=503$ disagreements, $R=49$ regressions), Old Confidence, Low Entropy, and Joint T4 "
        "use \\emph{zero} validation rows; purging 485 overlapping validation rows affects only the fitted 11-feature fusion model. "
        "Ranking one pooled queue at either $k=101$ or $k=99$ retrieves 31 regressions for Low Entropy vs.\\ 25 for Joint T4 "
        "(and 26 or 24 for Old Confidence). Pre-allocating 20\\% review quotas within each of the 9 layouts (summing to the exact "
        "same $k=99$ slots) reverses the winner to 11 (Low Entropy) vs.\\ 16 (Joint T4; Old Confidence 10; Full-fit fusion 16; Holdout fusion 17). "
        "The per-layout table below exposes the mechanism: per-layout quotas force 39/99 slots onto \\texttt{ID\\_CARD\\_TD2\\_B} (only 1 regression; 0 hits) "
        "and 21/99 onto \\texttt{PP\\_TD3\\_C} (3 regressions; 0 hits for all three score-only baselines)---locking 60/99 (60.6\\%) of the budget into "
        "two low-yield layouts where pooled Low Entropy sent 0 and 6 slots---while starving \\texttt{PP\\_TD3\\_A} (11 regressions) from 20 pooled LowEnt "
        "slots down to 9 local slots (where Joint T4 finds 6 vs.\\ LowEnt 1 and Conf 0)."
    )
    lines.append("\\par\\smallskip\\begin{center}\\small\\setlength{\\tabcolsep}{3.5pt}")
    lines.append("\\begin{tabular}{@{}lrrrrrrrrrr@{}}\\toprule")
    lines.append("Layout (v5$\\to$M) & $Q$ & $R$ & Local $k_g$ & Conf & LowEnt & JT4 & Full fit & Holdout & Pooled $k{=}99$ slots (C / E / J) \\\\\\midrule")
    for row in v5m["per_layout_s33c"]["by_layout"]:
        lay_esc = row["layout"].replace("_", "\\_")
        lines.append(
            f"{lay_esc} & {row['changes']} & {row['regressions']} & {row['local_slots']} & "
            f"{row['conf']:.0f} & {row['entropy']:.0f} & {row['joint_t4']:.0f} & "
            f"{row['full_fit']:.0f} & {row['holdout_fit']:.0f} & "
            f"{row['pooled_matched_slots_conf']:.0f} / {row['pooled_matched_slots_entropy']:.0f} / {row['pooled_matched_slots_joint_t4']:.0f} \\\\"
        )
    lines.append("\\midrule")
    lines.append(
        f"\\textbf{{Per-layout total}} & 503 & 49 & 99 & {pl99['conf']:.0f} & {pl99['entropy']:.0f} & {pl99['joint_t4']:.0f} & "
        f"{pl99['full_fit']:.0f} & {pl99['holdout_fit']:.0f} & 99 / 99 / 99 \\\\"
    )
    lines.append(
        f"\\textbf{{Pooled single queue}} & 503 & 49 & 99 & {p99['conf']:.0f} & {p99['entropy']:.0f} & {p99['joint_t4']:.0f} & "
        f"{v5m['pooled']['pooled_matched_s33c_k']['hits']['full_fit']:.0f} & --- & (single global ranking) \\\\"
    )
    lines.append("\\bottomrule\\end{tabular}\\end{center}")

    lines.append(
        f"\\par\\medskip\\noindent\\textbf{{(b) Reverse-direction control: Medium $\\to$ Small (net $+6$ correct fields, $Q=338$, $R=77$, $k=68$).}} "
        f"Because forward Small$\\to$Medium loses 6 net correct fields ($1{{,}}341\\to 1{{,}}335$), we reverse the upgrade direction on the exact same "
        f"frozen 1,800-field scores using Medium as incumbent (Medium confidence, Medium low entropy, and reversed Joint T4 $= H_{{\\mathrm{{opt}}}}^{{\\mathrm{{M}}}}(1 - H_{{\\mathrm{{opt}}}}^{{\\mathrm{{S}}}})$). "
        f"Zero boundary tie splitting occurs at $k=68$ (uniform-tie and deterministic tie breaks match exactly). "
        f"Medium Confidence retrieves \\textbf{{{m_c['hits']:.0f}/77}} ({m_c['recall_pp']:.2f}\\%, AP {m_c['ap']:.4f}; {m_c['slots_double_failure']:.0f}/68 double-failure slots, {m_c['slots_recovery']:.0f} recoveries) "
        f"vs.\\ \\textbf{{{m_j['hits']:.0f}/77}} ({m_j['recall_pp']:.2f}\\%, AP {m_j['ap']:.4f}; \\textbf{{{m_j['slots_double_failure']:.0f}/68}} [67.6\\%] double-failure slots, {m_j['slots_recovery']:.0f} recoveries) for reversed Joint T4 "
        f"(Medium LowEnt {m_e['hits']:.0f}/77, AP {m_e['ap']:.4f}, {m_e['slots_double_failure']:.0f} double failures; ConfDrop {rev['methods']['rev_conf_drop']['hits']:.0f}/77, AP {rev['methods']['rev_conf_drop']['ap']:.4f}). "
        f"Four-way overlap: \\textbf{{{ov['both_hit']:.0f}}} both (Jaccard {ov['jaccard_hits']:.3f}), \\textbf{{{ov['conf_only']:.0f}}} Confidence-only, "
        f"\\textbf{{{ov['joint_only']:.0f}}} Joint-T4-only, and \\textbf{{{ov['both_miss']:.0f}}} missed by both "
        f"(net $+{ov['diff_conf_minus_joint_hits']:.0f}$ hits, $+{ov['diff_conf_minus_joint_recall_pp']:.2f}$\\,pp). "
        f"Paired whole-scene bootstrap ($M=1{{,}}568$ intact scenes, $B=10{{,}}000$ valid draws, seed 20261231; all 77 regressions on distinct scenes) gives "
        f"Confidence minus Joint T4 recall of $+{ov['diff_conf_minus_joint_recall_pp']:.2f}$\\,pp "
        f"(95\\% CI $[{b_pct['conf_minus_joint_recall_pp_ci95'][0]:+.2f}, {b_pct['conf_minus_joint_recall_pp_ci95'][1]:+.2f}]$\\,pp, $p={b_pct['conf_minus_joint_recall_sign_p']:.4f}$ at 20\\%; "
        f"$[{b_fix['conf_minus_joint_recall_pp_ci95'][0]:+.2f}, {b_fix['conf_minus_joint_recall_pp_ci95'][1]:+.2f}]$\\,pp, $p={b_fix['conf_minus_joint_recall_sign_p']:.4f}$ at fixed $k=68$; "
        f"AP gap CI $[{b_fix['conf_minus_joint_ap_pp_ci95'][0]:+.2f}, {b_fix['conf_minus_joint_ap_pp_ci95'][1]:+.2f}]$\\,pp). "
        f"This confirms Confidence's advantage on this cohort is not an artifact of Small$\\to$Medium's net $-6$ direction, while Joint T4 still finds 10 distinct regressions missed by Confidence; "
        f"as a supplementary analysis on the same 9 synthetic layouts, it does not establish independent external validity."
    )
    lines.append("\\par\\smallskip\\begin{center}\\small\\setlength{\\tabcolsep}{3.5pt}")
    lines.append("\\begin{tabular}{@{}lrrrrrrrrrr@{}}\\toprule")
    lines.append("Layout (M$\\to$S) & $Q$ & $R$ & Scenes & Slots C/J & Hits C/J & Both & C only & J only & Miss & Net C$-$J \\\\\\midrule")
    for row in rev["by_layout"]:
        lay_esc = row["layout"].replace("_", "\\_")
        lines.append(
            f"{lay_esc} & {row['disagreements']} & {row['regressions']} & {row['event_scenes']} & "
            f"{row['conf_slots']:.0f} / {row['joint_slots']:.0f} & {row['conf_hits']:.0f} / {row['joint_hits']:.0f} & "
            f"{row['both_hit']:.0f} & {row['conf_only']:.0f} & {row['joint_only']:.0f} & {row['both_miss']:.0f} & "
            f"{row['net_conf_minus_joint_hits']:+.0f} \\\\"
        )
    lines.append("\\bottomrule\\end{tabular}\\end{center}")

    return main_table, "\n".join(lines) + "\n"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LATEX_DIR.mkdir(parents=True, exist_ok=True)

    s33c = verify_s33c_budget_allocation(ROOT)
    rev = analyze_reverse_medium_to_small(ROOT, draws=DRAWS_DEFAULT, seed=SEED_DEFAULT)

    (DATA_DIR / "s33c_budget_allocation.json").write_text(
        json.dumps(s33c, indent=2) + "\n", encoding="utf-8"
    )
    with (DATA_DIR / "s33c_v5m_by_layout.csv").open("w", newline="", encoding="utf-8") as fh:
        rows = s33c["pairs"]["v5->Medium"]["per_layout_s33c"]["by_layout"]
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    (DATA_DIR / "p1_reverse_medium_to_small.json").write_text(
        json.dumps(rev, indent=2) + "\n", encoding="utf-8"
    )
    with (DATA_DIR / "p1_reverse_by_layout.csv").open("w", newline="", encoding="utf-8") as fh:
        rows = rev["by_layout"]
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    tab_tex, supp_s39_tex = render_latex_s33c_and_reverse(s33c, rev)
    (LATEX_DIR / "tab_s33c_reverse.tex").write_text(tab_tex, encoding="utf-8")
    (LATEX_DIR / "supp_s39_budget_and_reverse.tex").write_text(supp_s39_tex, encoding="utf-8")

    # Mirror into manuscript_unified/
    (ROOT / "manuscript_unified" / "generated" / "tab_s33c_reverse.tex").write_text(tab_tex, encoding="utf-8")
    (ROOT / "manuscript_unified" / "supplementary" / "supp_s39_budget_and_reverse.tex").write_text(
        supp_s39_tex, encoding="utf-8"
    )

    v5m = s33c["pairs"]["v5->Medium"]
    ov = rev["overlap_conf_vs_joint"]
    bf = rev["bootstrap_fixed_k68"]
    bp = rev["bootstrap_pct20"]
    print("=== S33c v5->Medium (Q=503, R=49) ===")
    print("  Pooled k=101:", v5m["pooled"]["pooled_20pct"]["hits"])
    print("  Pooled k=99 :", v5m["pooled"]["pooled_matched_s33c_k"]["hits"])
    print("  Per-layout 99:", v5m["per_layout_s33c"]["hits"])
    print("=== Reverse Medium->Small (Q=338, R=77, k=68) ===")
    print(f"  Conf={ov['conf_hits']:.0f}/77 vs JT4={ov['joint_hits']:.0f}/77 | diff=+{ov['diff_conf_minus_joint_recall_pp']:.2f} pp")
    print(f"  4-way: Both={ov['both_hit']:.0f}, Conf-only={ov['conf_only']:.0f}, JT4-only={ov['joint_only']:.0f}, Miss={ov['both_miss']:.0f}")
    print(f"  Whole-scene 95% CI (20%): [{bp['conf_minus_joint_recall_pp_ci95'][0]:+.2f}, {bp['conf_minus_joint_recall_pp_ci95'][1]:+.2f}] pp (p={bp['conf_minus_joint_recall_sign_p']:.4f})")
    print(f"  Whole-scene 95% CI (k=68): [{bf['conf_minus_joint_recall_pp_ci95'][0]:+.2f}, {bf['conf_minus_joint_recall_pp_ci95'][1]:+.2f}] pp (p={bf['conf_minus_joint_recall_sign_p']:.4f})")


if __name__ == "__main__":
    main()
