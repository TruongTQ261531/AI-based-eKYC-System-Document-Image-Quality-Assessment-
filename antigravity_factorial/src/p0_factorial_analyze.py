"""P0 Step 3: Statistical analysis, stability-correctness gap, failure mechanisms, and fixed-budget triage.

Reads checkpointed JSONL outputs from p0_factorial_run.py and locked parameters from p0_pilot_lock.json,
computes paired physical-ID cluster bootstrap (B=10,000 draws across 33 physical-ID clusters) for:
  - 2x2 factorial main effects (Blur, Crop) and Interaction on regression rate, accuracy, CER, and T4 AUROC
  - 4-quadrant stability-correctness shifts (pilot-locked threshold + continuous T4 separation)
  - Output-level failure mechanism decomposition (non-decreasing T4 regressions, high-T4 errors, error taxonomy)
  - Fixed-budget disagreement triage across C00-C11 under BOTH 20% and pre-locked common fixed-k
  - Separate partial-clipping sensitivity analysis (33 matched fields, kept strictly separate from primary arm)
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "antigravity_factorial" / "src"))
sys.path.insert(0, str(ROOT / "antigravity_delta" / "local"))
sys.path.insert(0, str(ROOT / "reviewer_artifact_v12"))

from analyze import weights as tie_weights  # noqa: E402
from codh_core import auroc as exact_auroc  # noqa: E402
import factorial_core as fc  # noqa: E402

DRAWS_DEFAULT = 10000
SEED_DEFAULT = 20261231
READER_SEED_OFFSET = {"small": 11, "medium": 22, "v5": 33}
PAIR_SEED_OFFSET = {"small_to_medium": 101, "v5_to_medium": 202}


def _load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows.sort(key=lambda r: int(r["field_id"]))
    return rows


def _safe_auroc(y: np.ndarray, s: np.ndarray) -> float:
    val = exact_auroc(y, s)
    return float(val) if math.isfinite(val) else float("nan")


def analyze_factorial(root: Path = ROOT, draws: int = DRAWS_DEFAULT, seed: int = SEED_DEFAULT) -> Dict[str, Any]:
    data_dir = root / "antigravity_factorial" / "data"
    pilot = json.loads((data_dir / "p0_pilot_lock.json").read_bytes())
    roster_meta = json.loads((data_dir / "p0_roster_meta.json").read_bytes())
    rows = _load_jsonl(data_dir / "p0_factorial_records.jsonl")
    clip_path = data_dir / "p0_partial_clip_records.jsonl"
    clip_rows = _load_jsonl(clip_path) if clip_path.exists() else []

    n = len(rows)
    assert n == roster_meta["n_fields"] and n > 0
    pids = [int(r["physical_id"]) for r in rows]
    n_pids = len(set(pids))
    t4_thr = float(pilot["locked_parameters"]["t4_stability_threshold"])

    # Verify all 4 conditions present & non-clipping invariant on every primary row
    for r in rows:
        assert tuple(r["conditions"].keys()) == fc.CONDITIONS
        assert r["geometry"]["target_fully_inside"] is True
        assert math.isclose(r["geometry"]["containment_ratio"], 1.0, abs_tol=1e-12)
        assert r["geometry"]["all_in_frame"] is True

    # 1. Visual intervention verification across C00..C11
    visual_check = {}
    for cond in fc.CONDITIONS:
        laps = np.array([r["conditions"][cond]["visual"]["lap_var"] for r in rows], dtype=float)
        tens = np.array([r["conditions"][cond]["visual"]["tenengrad"] for r in rows], dtype=float)
        visual_check[cond] = {
            "median_lap_var": float(np.median(laps)),
            "mean_lap_var": float(np.mean(laps)),
            "median_tenengrad": float(np.median(tens)),
            "mean_tenengrad": float(np.mean(tens)),
        }
    geom_check = {
        "n_fields": n,
        "n_physical_ids": n_pids,
        "median_field_h": float(np.median([r["geometry"]["field_h"] for r in rows])),
        "median_field_w": float(np.median([r["geometry"]["field_w"] for r in rows])),
        "median_sigma_px": float(np.median([r["geometry"]["sigma_px"] for r in rows])),
        "median_dx_px": float(np.median([r["geometry"]["dx_px"] for r in rows])),
        "median_dy_px": float(np.median([r["geometry"]["dy_px"] for r in rows])),
        "min_containment_ratio": float(min(r["geometry"]["containment_ratio"] for r in rows)),
        "all_in_frame_count": sum(int(r["geometry"]["all_in_frame"]) for r in rows),
    }

    # 2. Per-reader, per-condition metrics + 2x2 factorial effects (paired cluster bootstrap by physical_id)
    readers_summary: Dict[str, Any] = {}
    quadrants_summary: Dict[str, Any] = {}
    quadrant_transitions: Dict[str, Any] = {}

    for rname in ("small", "medium", "v5"):
        per_cond = {}
        ok_mat = {}
        cer_mat = {}
        t4_mat = {}
        conf_mat = {}
        for cond in fc.CONDITIONS:
            ok_v = np.array([r["conditions"][cond]["readers"][rname]["ok"] for r in rows], dtype=int)
            cer_v = np.array([r["conditions"][cond]["readers"][rname]["cer"] for r in rows], dtype=float)
            emp_v = np.array([r["conditions"][cond]["readers"][rname]["empty"] for r in rows], dtype=int)
            chg_v = np.array([r["conditions"][cond]["readers"][rname]["changed_from_C00"] for r in rows], dtype=int)
            t4_v = np.array([r["conditions"][cond]["readers"][rname]["t4"] for r in rows], dtype=float)
            conf_v = np.array([r["conditions"][cond]["readers"][rname]["conf"] for r in rows], dtype=float)
            calls_v = np.array([r["conditions"][cond]["readers"][rname]["ocr_calls_total"] for r in rows], dtype=int)
            err_types = Counter(r["conditions"][cond]["readers"][rname]["error_type"] for r in rows)
            high_t4_err_types = Counter(
                r["conditions"][cond]["readers"][rname]["error_type"]
                for r in rows
                if r["conditions"][cond]["readers"][rname]["ok"] == 0
                and r["conditions"][cond]["readers"][rname]["t4"] >= t4_thr
            )

            ok_mat[cond], cer_mat[cond], t4_mat[cond], conf_mat[cond] = ok_v, cer_v, t4_v, conf_v
            auroc_t4 = _safe_auroc(ok_v, t4_v)
            auroc_conf = _safe_auroc(ok_v, conf_v)

            per_cond[cond] = {
                "n": n,
                "correct": int(ok_v.sum()),
                "acc_pct": float(100.0 * ok_v.mean()),
                "mean_cer": float(cer_v.mean()),
                "empty_count": int(emp_v.sum()),
                "changed_from_C00": int(chg_v.sum()),
                "mean_conf": float(conf_v.mean()),
                "mean_t4": float(t4_v.mean()),
                "median_t4": float(np.median(t4_v)),
                "auroc_t4": auroc_t4 if math.isfinite(auroc_t4) else None,
                "auroc_conf": auroc_conf if math.isfinite(auroc_conf) else None,
                "total_ocr_calls": int(calls_v.sum()),
                "error_types": dict(err_types),
                "high_t4_error_types": dict(high_t4_err_types),
            }

        # Paired physical-ID cluster bootstrap for reader accuracy, CER, and T4 AUROC factorial effects
        def reader_stat(idxs: np.ndarray) -> Dict[str, float]:
            a_eff = fc.factorial_effects(
                100.0 * ok_mat["C00"][idxs].mean(),
                100.0 * ok_mat["C10"][idxs].mean(),
                100.0 * ok_mat["C01"][idxs].mean(),
                100.0 * ok_mat["C11"][idxs].mean(),
            )
            c_eff = fc.factorial_effects(
                cer_mat["C00"][idxs].mean(),
                cer_mat["C10"][idxs].mean(),
                cer_mat["C01"][idxs].mean(),
                cer_mat["C11"][idxs].mean(),
            )
            au_t4 = [_safe_auroc(ok_mat[c][idxs], t4_mat[c][idxs]) for c in fc.CONDITIONS]
            au_c = [_safe_auroc(ok_mat[c][idxs], conf_mat[c][idxs]) for c in fc.CONDITIONS]
            out_s = {
                "acc_blur_pp": a_eff["blur_effect"],
                "acc_crop_pp": a_eff["crop_effect"],
                "acc_interaction_pp": a_eff["interaction"],
                "cer_blur": c_eff["blur_effect"],
                "cer_crop": c_eff["crop_effect"],
                "cer_interaction": c_eff["interaction"],
            }
            if all(math.isfinite(v) for v in au_t4):
                te = fc.factorial_effects(*[100.0 * v for v in au_t4])
                out_s["t4_auroc_blur_pp"] = te["blur_effect"]
                out_s["t4_auroc_crop_pp"] = te["crop_effect"]
                out_s["t4_auroc_interaction_pp"] = te["interaction"]
            else:
                out_s["t4_auroc_blur_pp"] = float("nan")
                out_s["t4_auroc_crop_pp"] = float("nan")
                out_s["t4_auroc_interaction_pp"] = float("nan")
            for ci, c in enumerate(fc.CONDITIONS):
                out_s[f"t4_minus_conf_auroc_{c}_pp"] = (
                    100.0 * (au_t4[ci] - au_c[ci]) if (math.isfinite(au_t4[ci]) and math.isfinite(au_c[ci])) else float("nan")
                )
            return out_s

        boot_r = fc.paired_cluster_bootstrap_statistic(
            pids, reader_stat, draws=draws, seed=seed + READER_SEED_OFFSET[rname]
        )
        readers_summary[rname] = {"by_condition": per_cond, "factorial_bootstrap": boot_r}

        # 4-quadrant stability-correctness analysis (locked pilot threshold + continuous)
        quads = {}
        q_labels = {}
        for cond in fc.CONDITIONS:
            quads[cond] = fc.stability_correctness_quadrants(ok_mat[cond], t4_mat[cond], t4_thr)
            # Also report fixed reference 0.65 sensitivity check (matches H4 threshold in paper)
            quads[cond]["wrong_t4_ge_065"] = int(np.sum((ok_mat[cond] == 0) & (t4_mat[cond] >= 0.65)))
            lbls = []
            for o, t in zip(ok_mat[cond], t4_mat[cond]):
                if o == 1 and t >= t4_thr:
                    lbls.append("CS")
                elif o == 1:
                    lbls.append("CU")
                elif t >= t4_thr:
                    lbls.append("WS")
                else:
                    lbls.append("WU")
            q_labels[cond] = lbls
        quadrants_summary[rname] = quads

        trans = {}
        for target_c in ("C10", "C01", "C11"):
            cnt = Counter(f"{a}->{b}" for a, b in zip(q_labels["C00"], q_labels[target_c]))
            trans[f"C00_to_{target_c}"] = dict(sorted(cnt.items()))
        quadrant_transitions[rname] = trans

    # 3. Pairwise regression factorial effects, failure mechanisms, and fixed-budget triage across C00..C11
    pairs_summary: Dict[str, Any] = {}
    pair_specs = [
        ("small_to_medium", "small", "medium"),
        ("v5_to_medium", "v5", "medium"),
    ]

    for pkey, old_r, new_r in pair_specs:
        reg_mat, fix_mat, dis_mat, dbl_mat = {}, {}, {}, {}
        t4_old_mat, t4_new_mat, conf_old_mat, conf_new_mat, ent_old_mat = {}, {}, {}, {}, {}
        old_ok_mat, new_ok_mat = {}, {}
        per_cond_pair = {}
        failure_mech = {}

        for cond in fc.CONDITIONS:
            dis_v = np.array([r["conditions"][cond]["pairs"][pkey]["disagree"] for r in rows], dtype=bool)
            reg_v = np.array([r["conditions"][cond]["pairs"][pkey]["regression"] for r in rows], dtype=int)
            fix_v = np.array([r["conditions"][cond]["pairs"][pkey]["recovery"] for r in rows], dtype=int)
            dbl_v = np.array([r["conditions"][cond]["pairs"][pkey]["double_failure"] for r in rows], dtype=int)
            o_ok = np.array([r["conditions"][cond]["readers"][old_r]["ok"] for r in rows], dtype=int)
            n_ok = np.array([r["conditions"][cond]["readers"][new_r]["ok"] for r in rows], dtype=int)
            t4_o = np.array([r["conditions"][cond]["readers"][old_r]["t4"] for r in rows], dtype=float)
            t4_n = np.array([r["conditions"][cond]["readers"][new_r]["t4"] for r in rows], dtype=float)
            c_o = np.array([r["conditions"][cond]["readers"][old_r]["conf"] for r in rows], dtype=float)
            c_n = np.array([r["conditions"][cond]["readers"][new_r]["conf"] for r in rows], dtype=float)
            e_o = np.array([1.0 - r["conditions"][cond]["readers"][old_r]["entropy"] for r in rows], dtype=float)

            reg_mat[cond], fix_mat[cond], dis_mat[cond], dbl_mat[cond] = reg_v, fix_v, dis_v, dbl_v
            old_ok_mat[cond], new_ok_mat[cond] = o_ok, n_ok
            t4_old_mat[cond], t4_new_mat[cond] = t4_o, t4_n
            conf_old_mat[cond], conf_new_mat[cond], ent_old_mat[cond] = c_o, c_n, e_o

            reg_pids = len({pids[i] for i in range(n) if reg_v[i] == 1})
            q_pids = len({pids[i] for i in range(n) if dis_v[i]})

            # Failure mechanisms on regressions in this condition
            reg_idxs = np.flatnonzero(reg_v == 1)
            no_t4_drop = int(np.sum(t4_n[reg_idxs] >= t4_o[reg_idxs])) if len(reg_idxs) else 0
            high_t4_new_on_reg = int(np.sum(t4_n[reg_idxs] >= t4_thr)) if len(reg_idxs) else 0
            low_t4_old_on_reg = int(np.sum(t4_o[reg_idxs] < t4_thr)) if len(reg_idxs) else 0
            reg_err_types = Counter(rows[i]["conditions"][cond]["readers"][new_r]["error_type"] for i in reg_idxs)

            per_cond_pair[cond] = {
                "n": n,
                "disagreements": int(dis_v.sum()),
                "regressions": int(reg_v.sum()),
                "regression_rate_pct": float(100.0 * reg_v.mean()),
                "recoveries": int(fix_v.sum()),
                "recovery_rate_pct": float(100.0 * fix_v.mean()),
                "double_failures": int(dbl_v.sum()),
                "double_failure_share_of_queue_pct": float(100.0 * dbl_v.sum() / dis_v.sum()) if dis_v.sum() else None,
                "net_acc_gain_pp": float(100.0 * (fix_v.sum() - reg_v.sum()) / n),
                "event_physical_ids": reg_pids,
                "queue_physical_ids": q_pids,
                "exhaustive_t4_extra_calls": int(
                    sum(
                        rows[i]["conditions"][cond]["readers"][old_r]["ocr_calls_extra"]
                        + rows[i]["conditions"][cond]["readers"][new_r]["ocr_calls_extra"]
                        for i in range(n)
                        if dis_v[i]
                    )
                ),
            }
            failure_mech[cond] = {
                "regressions": int(len(reg_idxs)),
                "regressions_without_t4_drop": no_t4_drop,
                "regressions_without_t4_drop_pct": float(100.0 * no_t4_drop / len(reg_idxs)) if len(reg_idxs) else None,
                "regressions_new_t4_ge_locked_thr": high_t4_new_on_reg,
                "regressions_old_t4_lt_locked_thr": low_t4_old_on_reg,
                "mean_old_t4_on_reg": float(t4_o[reg_idxs].mean()) if len(reg_idxs) else None,
                "mean_new_t4_on_reg": float(t4_n[reg_idxs].mean()) if len(reg_idxs) else None,
                "mean_old_conf_on_reg": float(c_o[reg_idxs].mean()) if len(reg_idxs) else None,
                "mean_new_conf_on_reg": float(c_n[reg_idxs].mean()) if len(reg_idxs) else None,
                "regression_new_error_types": dict(reg_err_types),
            }

        # Paired physical-ID cluster bootstrap for regression rate, disagreement rate, and recovery rate factorial effects
        def pair_stat(idxs: np.ndarray) -> Dict[str, float]:
            r_eff = fc.factorial_effects(
                100.0 * reg_mat["C00"][idxs].mean(),
                100.0 * reg_mat["C10"][idxs].mean(),
                100.0 * reg_mat["C01"][idxs].mean(),
                100.0 * reg_mat["C11"][idxs].mean(),
            )
            f_eff = fc.factorial_effects(
                100.0 * fix_mat["C00"][idxs].mean(),
                100.0 * fix_mat["C10"][idxs].mean(),
                100.0 * fix_mat["C01"][idxs].mean(),
                100.0 * fix_mat["C11"][idxs].mean(),
            )
            d_eff = fc.factorial_effects(
                100.0 * dis_mat["C00"][idxs].mean(),
                100.0 * dis_mat["C10"][idxs].mean(),
                100.0 * dis_mat["C01"][idxs].mean(),
                100.0 * dis_mat["C11"][idxs].mean(),
            )
            return {
                "reg_r00_pp": r_eff["r00"],
                "reg_r10_pp": r_eff["r10"],
                "reg_r01_pp": r_eff["r01"],
                "reg_r11_pp": r_eff["r11"],
                "reg_blur_pp": r_eff["blur_effect"],
                "reg_crop_pp": r_eff["crop_effect"],
                "reg_interaction_pp": r_eff["interaction"],
                "fix_blur_pp": f_eff["blur_effect"],
                "fix_crop_pp": f_eff["crop_effect"],
                "fix_interaction_pp": f_eff["interaction"],
                "disagree_blur_pp": d_eff["blur_effect"],
                "disagree_crop_pp": d_eff["crop_effect"],
                "disagree_interaction_pp": d_eff["interaction"],
            }

        boot_pair = fc.paired_cluster_bootstrap_statistic(
            pids, pair_stat, draws=draws, seed=seed + PAIR_SEED_OFFSET[pkey]
        )

        # Pre-locked rule for common fixed-k across all four queues (depends ONLY on queue sizes, NOT labels!):
        # k_common = min over c of max(1, round(Q_c / 5)), guaranteed valid 0 < k_common <= Q_c on all 4 queues.
        q_sizes = [int(dis_mat[c].sum()) for c in fc.CONDITIONS]
        k_common = min(max(1, round(q / 5)) for q in q_sizes) if min(q_sizes) > 0 else None

        triage_by_cond: Dict[str, Any] = {}
        triage_discordance: Dict[str, Any] = {}
        triage_boot: Dict[str, Any] = {}

        for cond in fc.CONDITIONS:
            scores = {
                "old_conf": conf_old_mat[cond],
                "conf_drop": conf_old_mat[cond] - conf_new_mat[cond],
                "low_entropy": ent_old_mat[cond],
                "joint_t4": t4_old_mat[cond] * (1.0 - t4_new_mat[cond]),
            }
            tq = fc.evaluate_queue(
                dis_mat[cond], old_ok_mat[cond], new_ok_mat[cond], scores, fixed_k=k_common
            )
            # Attach exact extra OCR call cost per method
            ex_calls = per_cond_pair[cond]["exhaustive_t4_extra_calls"]
            for mname in scores:
                tq["methods"][mname]["extra_ocr_calls"] = ex_calls if mname == "joint_t4" else 0
            triage_by_cond[cond] = tq

            # Discordance between OldConf and Joint T4 at 20% budget on this condition
            q_idx = np.flatnonzero(dis_mat[cond])
            if len(q_idx) > 0 and int(reg_mat[cond][q_idx].sum()) > 0:
                k20 = tq["k_pct20"]
                y_q = reg_mat[cond][q_idx]
                wc = tie_weights(scores["old_conf"][q_idx], k20)
                wj = tie_weights(scores["joint_t4"][q_idx], k20)
                rm = y_q == 1
                triage_discordance[cond] = {
                    "k20": k20,
                    "regressions": int(rm.sum()),
                    "both_hit": float(np.sum(wc[rm] * wj[rm])),
                    "conf_only": float(np.sum(wc[rm] * (1.0 - wj[rm]))),
                    "joint_only": float(np.sum((1.0 - wc[rm]) * wj[rm])),
                    "both_miss": float(np.sum((1.0 - wc[rm]) * (1.0 - wj[rm]))),
                    "conf_double_failure_slots": float(np.sum(wc * dbl_mat[cond][q_idx])),
                    "joint_double_failure_slots": float(np.sum(wj * dbl_mat[cond][q_idx])),
                }
            else:
                triage_discordance[cond] = {"k20": 0, "regressions": 0}

            # Paired physical-ID cluster bootstrap for Joint T4 - OldConf recall (pp) at 20% and fixed-k
            ev_pids = per_cond_pair[cond]["event_physical_ids"]
            if ev_pids >= 10:
                def tq_stat(idxs: np.ndarray, _c: str = cond) -> Dict[str, float]:
                    dm = dis_mat[_c][idxs]
                    qi = idxs[dm]
                    if len(qi) == 0:
                        return {"j_minus_c_r20_pp": float("nan"), "j_minus_c_rfixed_pp": float("nan")}
                    y_b = reg_mat[_c][qi]
                    nr = int(y_b.sum())
                    if nr == 0:
                        return {"j_minus_c_r20_pp": float("nan"), "j_minus_c_rfixed_pp": float("nan")}
                    sc_b = conf_old_mat[_c][qi]
                    sj_b = t4_old_mat[_c][qi] * (1.0 - t4_new_mat[_c][qi])
                    k20_b = max(1, round(len(qi) / 5))
                    r20_diff = 100.0 * float((tie_weights(sj_b, k20_b) - tie_weights(sc_b, k20_b)) @ y_b) / nr
                    if k_common is not None and k_common <= len(qi):
                        rf_diff = 100.0 * float((tie_weights(sj_b, k_common) - tie_weights(sc_b, k_common)) @ y_b) / nr
                    else:
                        rf_diff = float("nan")
                    return {"j_minus_c_r20_pp": r20_diff, "j_minus_c_rfixed_pp": rf_diff}

                triage_boot[cond] = fc.paired_cluster_bootstrap_statistic(
                    pids, tq_stat, draws=draws, seed=seed + 500 + PAIR_SEED_OFFSET[pkey] + fc.CONDITIONS.index(cond)
                )
            else:
                triage_boot[cond] = {
                    "suppressed_descriptive_only": True,
                    "event_physical_ids": ev_pids,
                    "reason": "Fewer than 10 regression-bearing physical-ID clusters.",
                }

        pairs_summary[pkey] = {
            "old_reader": old_r,
            "new_reader": new_r,
            "same_vocabulary": bool(pkey == "small_to_medium"),
            "k_common_locked_rule": "min_c max(1, round(Q_c / 5))",
            "k_common": k_common,
            "by_condition": per_cond_pair,
            "factorial_bootstrap": boot_pair,
            "failure_mechanisms": failure_mech,
            "triage_by_condition": triage_by_cond,
            "triage_discordance_pct20": triage_discordance,
            "triage_bootstrap": triage_boot,
        }

    # 4. Separate Partial-Clipping Sensitivity Summary (33 matched fields, 1/physical ID)
    partial_clip_summary = None
    if clip_rows:
        primary_by_id = {int(r["field_id"]): r for r in rows}
        matched_ids = [int(c["field_id"]) for c in clip_rows]
        arm_table = {}
        for arm_name, src, ckey in [
            ("C00_clean", "primary", "C00"),
            ("C01_nonclip", "primary", "C01"),
            ("C01_partial_clip", "clip", "C01_clip"),
            ("C10_blur", "primary", "C10"),
            ("C11_blur_nonclip", "primary", "C11"),
            ("C11_blur_partial_clip", "clip", "C11_clip"),
        ]:
            src_rows = [primary_by_id[fid] if src == "primary" else next(x for x in clip_rows if int(x["field_id"]) == fid) for fid in matched_ids]
            s_ok = [x["conditions"][ckey]["readers"]["small"]["ok"] for x in src_rows]
            m_ok = [x["conditions"][ckey]["readers"]["medium"]["ok"] for x in src_rows]
            s_t4 = [x["conditions"][ckey]["readers"]["small"]["t4"] for x in src_rows]
            m_t4 = [x["conditions"][ckey]["readers"]["medium"]["t4"] for x in src_rows]
            reg = [x["conditions"][ckey]["pairs"]["small_to_medium"]["regression"] for x in src_rows]
            dis = [x["conditions"][ckey]["pairs"]["small_to_medium"]["disagree"] for x in src_rows]
            arm_table[arm_name] = {
                "n": len(src_rows),
                "small_acc_pct": float(100.0 * np.mean(s_ok)),
                "medium_acc_pct": float(100.0 * np.mean(m_ok)),
                "small_mean_t4": float(np.mean(s_t4)),
                "medium_mean_t4": float(np.mean(m_t4)),
                "disagreements": int(sum(dis)),
                "regressions": int(sum(reg)),
            }
        partial_clip_summary = {
            "n_fields": len(clip_rows),
            "n_physical_ids": len({int(c["physical_id"]) for c in clip_rows}),
            "shift_x_frac": 0.42,
            "mean_containment_ratio": float(np.mean([c["geometry"]["containment_ratio"] for c in clip_rows])),
            "min_containment_ratio": float(min(c["geometry"]["containment_ratio"] for c in clip_rows)),
            "arms": arm_table,
        }

    result = {
        "cohort": "MIDV-500/2019 Clean (33 disjoint evaluation physical IDs x 6 distinct clips = 198 paired fields)",
        "docxpand_raw_blocker_note": "Raw 18.34 GB sequential DocXPand-25k.tar.gz is not cached locally (measured 0.69 MB/s ~7.3h to stream past fields/ across all 9 layouts); P1 uses the frozen 1,800-field DocXPand numeric records while P0 executes full 2x2 factorial OCR on local verified MIDV-500/2019 Clean photographs with pinned PP-OCRv6 Small/Medium/v5 weights.",
        "pilot_lock": pilot["locked_parameters"],
        "roster_meta": roster_meta,
        "geometry_verification": geom_check,
        "visual_verification": visual_check,
        "readers": readers_summary,
        "stability_correctness_quadrants": quadrants_summary,
        "quadrant_transitions": quadrant_transitions,
        "pairs": pairs_summary,
        "partial_clip_sensitivity_separate": partial_clip_summary,
    }

    (data_dir / "p0_factorial_summary.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )

    # Export CSV tables
    with (data_dir / "p0_condition_metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "pair", "condition", "n", "old_acc_pct", "new_acc_pct", "old_cer", "new_cer",
            "disagreements", "regressions", "reg_rate_pct", "recoveries", "double_failures",
            "event_pids", "old_t4_auroc", "new_t4_auroc", "median_lap_var",
        ])
        for pkey, old_r, new_r in pair_specs:
            for c in fc.CONDITIONS:
                pc = pairs_summary[pkey]["by_condition"][c]
                ro = readers_summary[old_r]["by_condition"][c]
                rn = readers_summary[new_r]["by_condition"][c]
                w.writerow([
                    pkey, c, n, f"{ro['acc_pct']:.2f}", f"{rn['acc_pct']:.2f}",
                    f"{ro['mean_cer']:.4f}", f"{rn['mean_cer']:.4f}",
                    pc["disagreements"], pc["regressions"], f"{pc['regression_rate_pct']:.2f}",
                    pc["recoveries"], pc["double_failures"], pc["event_physical_ids"],
                    "" if ro["auroc_t4"] is None else f"{ro['auroc_t4']:.4f}",
                    "" if rn["auroc_t4"] is None else f"{rn['auroc_t4']:.4f}",
                    f"{visual_check[c]['median_lap_var']:.2f}",
                ])

    with (data_dir / "p0_triage_conditions.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "pair", "condition", "queue_size", "regressions", "method",
            "k_pct20", "pct20_hits", "pct20_missed", "pct20_recall_pct",
            "k_fixed", "fixed_hits", "fixed_missed", "fixed_recall_pct",
            "ap", "extra_ocr_calls",
        ])
        for pkey, _, _ in pair_specs:
            for c in fc.CONDITIONS:
                tq = pairs_summary[pkey]["triage_by_condition"][c]
                for mname, mv in tq["methods"].items():
                    w.writerow([
                        pkey, c, tq["queue_size"], tq["regressions"], mname,
                        mv.get("pct20_k", 0), f"{mv['pct20_hits']:.4f}", f"{mv['pct20_missed']:.4f}",
                        "" if mv["pct20_recall"] is None else f"{100*mv['pct20_recall']:.2f}",
                        "" if mv.get("fixed_k") is None else mv["fixed_k"],
                        "" if mv.get("fixed_hits") is None else f"{mv['fixed_hits']:.4f}",
                        "" if mv.get("fixed_missed") is None else f"{mv['fixed_missed']:.4f}",
                        "" if mv.get("fixed_recall") is None else f"{100*mv['fixed_recall']:.2f}",
                        "" if mv["ap"] is None else f"{mv['ap']:.4f}",
                        mv["extra_ocr_calls"],
                    ])

    with (data_dir / "p0_quadrants.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "reader", "condition", "threshold", "n",
            "correct_stable", "correct_unstable", "wrong_stable", "wrong_unstable",
            "wrong_stable_share_of_errors_pct", "mean_t4_correct", "mean_t4_wrong", "t4_separation_gap",
        ])
        for rname in ("small", "medium", "v5"):
            for c in fc.CONDITIONS:
                q = quadrants_summary[rname][c]
                w.writerow([
                    rname, c, q["threshold"], q["n"],
                    q["correct_stable"], q["correct_unstable"], q["wrong_stable"], q["wrong_unstable"],
                    "" if q["wrong_stable_share_of_errors_pct"] is None else f"{q['wrong_stable_share_of_errors_pct']:.2f}",
                    "" if q["mean_t4_correct"] is None else f"{q['mean_t4_correct']:.4f}",
                    "" if q["mean_t4_wrong"] is None else f"{q['mean_t4_wrong']:.4f}",
                    "" if q["t4_separation_gap"] is None else f"{q['t4_separation_gap']:.4f}",
                ])

    return result


def main() -> None:
    res = analyze_factorial(ROOT, draws=DRAWS_DEFAULT, seed=SEED_DEFAULT)
    print("=== P0 VISUAL & GEOMETRY VERIFICATION ===")
    print("Geometry:", json.dumps(res["geometry_verification"]))
    for c, v in res["visual_verification"].items():
        print(f"  {c}: median_lap={v['median_lap_var']:.1f}, median_tenengrad={v['median_tenengrad']:.1f}")

    print("\n=== P0 READER ACCURACY, CER & T4 AUROC (2x2 FACTORIAL) ===")
    for rname in ("small", "medium", "v5"):
        r = res["readers"][rname]
        print(f"[{rname.upper()}]")
        for c in fc.CONDITIONS:
            bc = r["by_condition"][c]
            print(f"  {c}: acc={bc['acc_pct']:.2f}% ({bc['correct']}/{bc['n']}), CER={bc['mean_cer']:.4f}, chg={bc['changed_from_C00']}, T4_AUROC={bc['auroc_t4']:.4f}, Conf_AUROC={bc['auroc_conf']:.4f}")
        bm = r["factorial_bootstrap"]["metrics"]
        for m in ("acc_blur_pp", "acc_crop_pp", "acc_interaction_pp", "cer_blur", "cer_crop", "cer_interaction", "t4_auroc_blur_pp", "t4_auroc_crop_pp", "t4_auroc_interaction_pp"):
            v = bm[m]
            print(f"  EFFECT {m:<24}: {v['point']:+.4f}  95% CI [{v['ci95_lo']:+.4f}, {v['ci95_hi']:+.4f}]  p={v['p_two_sided_sign_tail']:.4f}")

    print("\n=== P0 PAIRWISE REGRESSION EFFECTS & TRIAGE ===")
    for pkey in ("small_to_medium", "v5_to_medium"):
        p = res["pairs"][pkey]
        print(f"\n[{pkey.upper()}] (k_common={p['k_common']})")
        for c in fc.CONDITIONS:
            bc = p["by_condition"][c]
            fm = p["failure_mechanisms"][c]
            print(f"  {c}: Q={bc['disagreements']}, R={bc['regressions']} ({bc['regression_rate_pct']:.2f}%, {bc['event_physical_ids']} pids), F={bc['recoveries']}, D={bc['double_failures']} | no_T4_drop={fm['regressions_without_t4_drop']}/{fm['regressions']}")
        bm = p["factorial_bootstrap"]["metrics"]
        for m in ("reg_blur_pp", "reg_crop_pp", "reg_interaction_pp", "disagree_blur_pp", "disagree_crop_pp", "disagree_interaction_pp"):
            v = bm[m]
            print(f"  EFFECT {m:<24}: {v['point']:+.3f} pp  95% CI [{v['ci95_lo']:+.3f}, {v['ci95_hi']:+.3f}]  p={v['p_two_sided_sign_tail']:.4f}")
        print("  TRIAGE:")
        for c in fc.CONDITIONS:
            tq = p["triage_by_condition"][c]
            line = f"    {c} (Q={tq['queue_size']}, R={tq['regressions']}, k20={tq['k_pct20']}, kf={tq['k_fixed']}):"
            for mn in ("old_conf", "conf_drop", "low_entropy", "joint_t4"):
                mv = tq["methods"][mn]
                line += f" {mn}={mv['pct20_hits']:.1f}/f:{mv['fixed_hits']:.1f}(AP={mv['ap']:.3f})" if mv["ap"] is not None else f" {mn}=n/a"
            print(line)

    print("\n=== P0 STABILITY-CORRECTNESS QUADRANTS (locked tau_T4 =", res["pilot_lock"]["t4_stability_threshold"], ") ===")
    for rname in ("small", "medium"):
        print(f"[{rname.upper()}]")
        for c in fc.CONDITIONS:
            q = res["stability_correctness_quadrants"][rname][c]
            print(f"  {c}: CS={q['correct_stable']}, CU={q['correct_unstable']}, WS={q['wrong_stable']}, WU={q['wrong_unstable']} (WS/err={q['wrong_stable_share_of_errors_pct']:.1f}%, gap={q['t4_separation_gap']:.3f})")

    if res["partial_clip_sensitivity_separate"]:
        print("\n=== SEPARATE PARTIAL-CLIPPING SENSITIVITY (n=33) ===")
        print(json.dumps(res["partial_clip_sensitivity_separate"], indent=2))


if __name__ == "__main__":
    main()
