"""Comprehensive Cluster-Aware Confirmatory Analysis for:
  - Suite 1 (M519-TEST): 33 active unseen templates (35 split), 750 fields, 5 OCR readers
  - Suite 2 (M20-CONF): 360 locked G13 physical IDs (720 captures, 1,492 shared + 1,644 all runtime crops), 5 OCR readers
  - Suite 3 (M519-PROSP): 100% prospective untouched frames (cands[1]) across 33 active unseen templates, 5 OCR readers,
      including compute-matched Fixed Multi-Severity Grids (Grid-6 & Grid-12), binary null-canvas falsification,
      0-query flat-crop control, full 3-way {C->E, E->C, E->E'} J-CODH triage, and Capability-Drop Circuit-Breaker.

Stage G statistical rigor upgrades (resolving all Reviewer A/B/C audit findings):
  - Exact tie-averaged AURC, Risk@Cov, and PR-AUC (order-invariant)
  - Strictly non-transductive streaming DEV-fitted ECDF Hybrid (plus batch check)
  - Apples-to-apples M20 capture-level baselines: 0-probe all_present & all_present * doc_conf
  - Full observable unlabeled disagreement queue (including E->E' double-failures) for J-CODH / DISCERN triage
  - Deduplicated 8 unique unordered pairs + 10 explicitly labeled directed queues
  - Phipson-Smyth (1+c)/(B+1) bootstrap p-value floor + automatic suppression when minority clusters k < 10
  - Family-wise Holm-Bonferroni and Benjamini-Hochberg FDR adjusted p-values

Zero PII, zero raw images, zero private transcript text emitted to public JSON.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np
from scipy.stats import wilcoxon

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.evidence_contract.novelty_expansion.codh_core import (
    GradientBoostedStumps,
    L2LogisticCalibrator,
    auroc,
    aurc,
    bh_fdr,
    build_msce_features,
    capability_drop_circuit_breaker,
    classify_error_mechanism,
    delta_codh_scores,
    fit_risk_threshold,
    holm_bonferroni,
    j_codh_triage_score,
    max_tie_mass,
    paired_cluster_bootstrap,
    pr_auc,
    risk_at_cov,
    streaming_ecdf_hybrid,
    uaha_transfer_threshold,
    unlabeled_ecdf_hybrid,
    uqmt_transfer_threshold,
    wilson_ci,
)

LOCAL_M519 = REPO / "research/evidence_contract/local/novelty_expansion/m519"
LOCAL_M20 = REPO / "research/evidence_contract/local/novelty_expansion/m20"
LOCAL_PROSP = REPO / "research/evidence_contract/local/novelty_expansion/m519_prosp"
OUT_DIR = REPO / "research/evidence_contract/novelty_expansion"

READERS = ("rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5")

# 8 unique unordered engine pairs (avoiding mirror double-counting!)
UNIQUE_PAIRS = (
    ("rapid_v4", "rapid_v5", "same_family_upgrade"),
    ("rapid_v5", "pp_v6", "same_family_upgrade"),
    ("rapid_v4", "pp_v6", "same_family_upgrade"),
    ("rapid_v5", "easyocr_en_g2", "cross_architecture"),
    ("pp_v6", "easyocr_en_g2", "cross_architecture"),
    ("rapid_v5", "tesseract_v5", "cross_architecture"),
    ("pp_v6", "tesseract_v5", "cross_architecture"),
    ("easyocr_en_g2", "tesseract_v5", "cross_architecture"),
)

# 10 directed transfer/triage pairs (explicitly labeled as directed!)
DIRECTED_PAIRS = (
    ("rapid_v4", "rapid_v5", "same_family_upgrade"),
    ("rapid_v5", "pp_v6", "same_family_upgrade"),
    ("rapid_v4", "pp_v6", "same_family_upgrade"),
    ("rapid_v5", "easyocr_en_g2", "cross_architecture"),
    ("pp_v6", "easyocr_en_g2", "cross_architecture"),
    ("easyocr_en_g2", "pp_v6", "cross_architecture"),
    ("rapid_v5", "tesseract_v5", "cross_architecture"),
    ("pp_v6", "tesseract_v5", "cross_architecture"),
    ("tesseract_v5", "pp_v6", "cross_architecture"),
    ("easyocr_en_g2", "tesseract_v5", "cross_architecture"),
)

# Frozen 0-query flat-crop pixel filter thresholds (from M519-DEV inspection: lap_var < 2.0 or michelson < 0.05)
ZERO_Q_LAP_THR = 2.0
ZERO_Q_MICH_THR = 0.05


def load_suite(local_dir: Path, meta_file: str):
    meta = json.loads((local_dir / meta_file).read_bytes())
    r_data = {}
    for r in READERS:
        p = local_dir / f"reader_{r}.json"
        if p.exists():
            r_data[r] = json.loads(p.read_bytes())
    return meta, r_data


def attach_readers(records: List[dict], r_data: Dict[str, dict]):
    merged = []
    for i, rec in enumerate(records):
        item = dict(rec)
        is_flat_0q = (float(rec.get("lap_var", 100.0)) < ZERO_Q_LAP_THR) or (float(rec.get("michelson", 1.0)) < ZERO_Q_MICH_THR)
        item["is_flat_0q"] = int(is_flat_0q)
        item["readers"] = {}
        for rname, payload in r_data.items():
            pf = payload["per_field"][i]
            pf_copy = dict(pf)
            bnd = float(pf.get("bnd_sim", 1.0))
            pf_copy["bnd_sim"] = bnd
            pf_copy["codh_plus"] = float(0.75 * pf["h_opt"] + 0.25 * bnd)
            null_ned = float(pf.get("null_ned", 1.0))
            null_fp = int(pf.get("null_exact_fp", 0))
            nb = 0.0 if null_fp else 1.0
            pf_copy["null_ned"] = null_ned
            pf_copy["null_exact_fp"] = null_fp
            # Primary binary exact-match null-canvas gate (eliminates M20 soft-overlap penalty!)
            pf_copy["h_opt_bin"] = float(nb * pf["h_opt"])
            pf_copy["step2_bin"] = float(nb * pf["step2"])
            pf_copy["codh_plus_bin"] = float(nb * pf_copy["codh_plus"])
            pf_copy["tta_sim_bin"] = float(nb * pf["tta_sim"])
            # 0-query flat-crop pixel filter ablation (zero extra OCR calls!)
            pf_copy["h_opt_0q_blank"] = 0.0 if is_flat_0q else float(pf["h_opt"])
            # Soft-NED null gate preserved as ablation
            pf_copy["h_opt_na"] = float(pf.get("h_opt_na", null_ned * pf["h_opt"]))
            pf_copy["codh_plus_na"] = float(pf.get("codh_plus_na", null_ned * pf_copy["codh_plus"]))
            pf_copy["tta_sim_na"] = float(null_ned * pf["tta_sim"])
            # Compute-matched fixed multi-severity grids (present on M519-PROSP)
            for gk in ("grid6_ex", "grid6_sim", "grid12_ex", "grid12_sim"):
                if gk in pf:
                    pf_copy[f"{gk}_bin"] = float(nb * pf[gk])
            item["readers"][rname] = pf_copy
        merged.append(item)
    return merged


def apply_family_multiplicity(contrasts_by_reader: Dict[str, Dict[str, dict]], readers: Sequence[str]):
    """Attach Holm-Bonferroni & BH-FDR adjusted p-values per contrast family across readers."""
    all_ckeys = sorted({ck for r in readers for ck in contrasts_by_reader[r].keys()})
    for ck in all_ckeys:
        # Check if contrast has 'auroc'/'aurc' subdicts or is a flat bootstrap dict
        sample = next((contrasts_by_reader[r][ck] for r in readers if ck in contrasts_by_reader[r]), None)
        if sample is None:
            continue
        if "auroc" in sample:
            for mkey in ("auroc", "aurc"):
                r_list = [r for r in readers if ck in contrasts_by_reader[r] and mkey in contrasts_by_reader[r][ck]]
                pvals = [contrasts_by_reader[r][ck][mkey]["p_two_sided"] for r in r_list]
                hb = holm_bonferroni(pvals)
                fdr = bh_fdr(pvals)
                for r, hp, qp in zip(r_list, hb, fdr):
                    contrasts_by_reader[r][ck][mkey]["p_holm"] = hp
                    contrasts_by_reader[r][ck][mkey]["q_bh_fdr"] = qp
        else:
            r_list = [r for r in readers if ck in contrasts_by_reader[r]]
            pvals = [contrasts_by_reader[r][ck]["p_two_sided"] for r in r_list]
            hb = holm_bonferroni(pvals)
            fdr = bh_fdr(pvals)
            for r, hp, qp in zip(r_list, hb, fdr):
                contrasts_by_reader[r][ck]["p_holm"] = hp
                contrasts_by_reader[r][ck]["q_bh_fdr"] = qp


def evaluate_suite_H1_H2(
    dev_recs: List[dict],
    test_recs: List[dict],
    cluster_key: str,
    readers: Sequence[str],
    boot_draws: int = 5000,
    has_boundary: bool = True,
    has_fixed_grids: bool = False,
):
    """Evaluate field-level physical DIQA & streaming hybrid fusion with exact tie-averaged metrics."""
    sup_models = {}
    for rname in readers:
        X_dev = build_msce_features(dev_recs, rname)
        y_dev = np.array([r["readers"][rname]["correct"] for r in dev_recs], dtype=int)
        lr = L2LogisticCalibrator(l2=1.0).fit(X_dev, y_dev)
        gb = GradientBoostedStumps(n_estimators=40, lr=0.15).fit(X_dev, y_dev)
        sup_models[rname] = (lr, gb)

    out = {}
    contrasts_by_reader = {}
    clusters = [r[cluster_key] for r in test_recs]

    for rname in readers:
        ys = np.array([r["readers"][rname]["correct"] for r in test_recs], dtype=int)
        confs = np.array([r["readers"][rname]["conf"] for r in test_recs], dtype=float)
        dev_confs = np.array([r["readers"][rname]["conf"] for r in dev_recs], dtype=float)

        h_raw = np.array([r["readers"][rname]["h_opt"] for r in test_recs], dtype=float)
        h_bin = np.array([r["readers"][rname]["h_opt_bin"] for r in test_recs], dtype=float)
        h_t2_bin = np.array([r["readers"][rname]["step2_bin"] for r in test_recs], dtype=float)
        h_0q = np.array([r["readers"][rname]["h_opt_0q_blank"] for r in test_recs], dtype=float)
        h_soft = np.array([r["readers"][rname]["h_opt_na"] for r in test_recs], dtype=float)
        tta_raw = np.array([r["readers"][rname]["tta_sim"] for r in test_recs], dtype=float)
        tta_bin = np.array([r["readers"][rname]["tta_sim_bin"] for r in test_recs], dtype=float)

        dev_h_bin = np.array([r["readers"][rname]["h_opt_bin"] for r in dev_recs], dtype=float)
        dev_h_t2_bin = np.array([r["readers"][rname]["step2_bin"] for r in dev_recs], dtype=float)

        # Strictly non-transductive streaming ECDF Hybrid (reference fitted ONLY on unlabeled DEV!)
        hyb_stream_t4 = streaming_ecdf_hybrid(dev_h_bin, dev_confs, h_bin, confs)
        hyb_stream_t2 = streaming_ecdf_hybrid(dev_h_t2_bin, dev_confs, h_t2_bin, confs)
        hyb_batch_t4 = unlabeled_ecdf_hybrid(h_bin, confs)

        X_test = build_msce_features(test_recs, rname)
        lr, gb = sup_models[rname]
        msce_lr = lr.predict_proba(X_test)
        msce_gb = gb.predict_proba(X_test)

        sig_map = {
            "B0_mobilenet_clean": np.array([r["mobilenet_clean"] for r in test_recs], dtype=float),
            "B1a_lap_var": np.array([r["lap_var"] for r in test_recs], dtype=float),
            "B1b_tenengrad_cgdiqa": np.array([r["tenengrad"] for r in test_recs], dtype=float),
            "B1c_crop_height": np.array([r["crop_h"] for r in test_recs], dtype=float),
            "B1d_michelson_contrast": np.array([r["michelson"] for r in test_recs], dtype=float),
            "B2_native_conf": confs,
            "B3a_fixed_tta_exact": np.array([r["readers"][rname]["tta_exact"] for r in test_recs], dtype=float),
            "B3b_fixed_tta_sim": tta_raw,
            "B3c_na_fixed_tta_bin": tta_bin,
            "B4a_msce_logistic_in_ver": msce_lr,
            "B4b_msce_gbdt_in_ver": msce_gb,
            "ABL_blur_only": np.array([r["readers"][rname]["blur"] for r in test_recs], dtype=float),
            "ABL_scale_only": np.array([r["readers"][rname]["scale"] for r in test_recs], dtype=float),
            "ABL_contrast_only": np.array([r["readers"][rname]["contrast"] for r in test_recs], dtype=float),
            "ABL_step1": np.array([r["readers"][rname]["step1"] for r in test_recs], dtype=float),
            "ABL_step2_raw": np.array([r["readers"][rname]["step2"] for r in test_recs], dtype=float),
            "ABL_step3": np.array([r["readers"][rname]["step3"] for r in test_recs], dtype=float),
            "ABL_discrete_no_interp": np.array([r["readers"][rname]["h_opt_discrete"] for r in test_recs], dtype=float),
            "ABL_ab_codh_raw": h_raw,
            "ABL_0q_flat_filter": h_0q,
            "ABL_na_codh_soft_ned": h_soft,
            "OUR_na_codh_t2_fast": h_t2_bin,
            "OUR_na_codh_t4_bin": h_bin,
            "OUR_hybrid_stream_t2": hyb_stream_t2,
            "OUR_hybrid_stream_t4": hyb_stream_t4,
            "ABL_hybrid_batch_t4": hyb_batch_t4,
        }
        if has_boundary:
            sig_map["ABL_boundary_only"] = np.array([r["readers"][rname]["bnd_sim"] for r in test_recs], dtype=float)
            sig_map["ABL_codh_plus_bin"] = np.array([r["readers"][rname]["codh_plus_bin"] for r in test_recs], dtype=float)
            sig_map["ABL_codh_plus_soft"] = np.array([r["readers"][rname]["codh_plus_na"] for r in test_recs], dtype=float)
        if has_fixed_grids:
            sig_map["CTRL_grid6_ex_bin"] = np.array([r["readers"][rname]["grid6_ex_bin"] for r in test_recs], dtype=float)
            sig_map["CTRL_grid6_sim_bin"] = np.array([r["readers"][rname]["grid6_sim_bin"] for r in test_recs], dtype=float)
            sig_map["CTRL_grid12_ex_bin"] = np.array([r["readers"][rname]["grid12_ex_bin"] for r in test_recs], dtype=float)
            sig_map["CTRL_grid12_sim_bin"] = np.array([r["readers"][rname]["grid12_sim_bin"] for r in test_recs], dtype=float)

        hc_mask = confs >= 0.85
        hc_ys = ys[hc_mask]
        hc_cl = [c for c, m in zip(clusters, hc_mask) if m]

        metrics_tbl = {}
        for sname, sc in sig_map.items():
            tm_frac, tm_err = max_tie_mass(sc, ys)
            metrics_tbl[sname] = {
                "auroc": auroc(ys, sc),
                "aurc": aurc(ys, sc),
                "risk_at_80": risk_at_cov(ys, sc, 0.80),
                "risk_at_60": risk_at_cov(ys, sc, 0.60),
                "hc_auroc": auroc(hc_ys, sc[hc_mask]) if int(hc_mask.sum()) >= 10 else float("nan"),
                "max_tie_frac": tm_frac,
                "max_tie_err": tm_err,
            }

        contrast_specs = [
            ("na_t4_vs_mobilenet", "OUR_na_codh_t4_bin", "B0_mobilenet_clean"),
            ("na_t4_vs_tenengrad", "OUR_na_codh_t4_bin", "B1b_tenengrad_cgdiqa"),
            ("na_t4_vs_fixed_tta_raw", "OUR_na_codh_t4_bin", "B3b_fixed_tta_sim"),
            ("na_t4_vs_na_fixed_tta_bin", "OUR_na_codh_t4_bin", "B3c_na_fixed_tta_bin"),
            ("na_t4_vs_raw_ab_codh", "OUR_na_codh_t4_bin", "ABL_ab_codh_raw"),
            ("na_t4_vs_0q_flat_filter", "OUR_na_codh_t4_bin", "ABL_0q_flat_filter"),
            ("na_t4_vs_native_conf", "OUR_na_codh_t4_bin", "B2_native_conf"),
            ("na_t4_vs_msce_gbdt", "OUR_na_codh_t4_bin", "B4b_msce_gbdt_in_ver"),
            ("na_t2_vs_na_fixed_tta_bin", "OUR_na_codh_t2_fast", "B3c_na_fixed_tta_bin"),
            ("na_t2_vs_na_t4", "OUR_na_codh_t2_fast", "OUR_na_codh_t4_bin"),
            ("hybrid_stream_t4_vs_conf", "OUR_hybrid_stream_t4", "B2_native_conf"),
            ("hybrid_stream_t2_vs_conf", "OUR_hybrid_stream_t2", "B2_native_conf"),
            ("hybrid_stream_t4_vs_gbdt", "OUR_hybrid_stream_t4", "B4b_msce_gbdt_in_ver"),
        ]
        if has_fixed_grids:
            contrast_specs.extend([
                ("na_t2_vs_grid6_ex", "OUR_na_codh_t2_fast", "CTRL_grid6_ex_bin"),
                ("na_t2_vs_grid6_sim", "OUR_na_codh_t2_fast", "CTRL_grid6_sim_bin"),
                ("na_t2_vs_grid12_ex", "OUR_na_codh_t2_fast", "CTRL_grid12_ex_bin"),
                ("na_t4_vs_grid12_ex", "OUR_na_codh_t4_bin", "CTRL_grid12_ex_bin"),
                ("na_t4_vs_grid12_sim", "OUR_na_codh_t4_bin", "CTRL_grid12_sim_bin"),
            ])

        contrasts = {}
        for cname, a_key, b_key in contrast_specs:
            contrasts[cname] = {
                "auroc": paired_cluster_bootstrap(ys, sig_map[a_key], sig_map[b_key], clusters, auroc, draws=boot_draws),
                "aurc": paired_cluster_bootstrap(ys, sig_map[a_key], sig_map[b_key], clusters, aurc, draws=boot_draws),
            }
        if int(hc_mask.sum()) >= 10 and 0 < int(hc_ys.sum()) < len(hc_ys):
            contrasts["hc_na_t4_vs_conf"] = paired_cluster_bootstrap(
                hc_ys, sig_map["OUR_na_codh_t4_bin"][hc_mask], sig_map["B2_native_conf"][hc_mask], hc_cl, auroc, draws=boot_draws
            )
            contrasts["hc_hybrid_stream_vs_conf"] = paired_cluster_bootstrap(
                hc_ys, sig_map["OUR_hybrid_stream_t4"][hc_mask], sig_map["B2_native_conf"][hc_mask], hc_cl, auroc, draws=boot_draws
            )
        contrasts_by_reader[rname] = contrasts

        by_regime = {}
        strat_key = "quality_label" if "quality_label" in test_recs[0] else ("modality" if "modality" in test_recs[0] else None)
        if strat_key is not None:
            for q in sorted({r[strat_key] for r in test_recs}):
                idx = [i for i, r in enumerate(test_recs) if r[strat_key] == q]
                if idx:
                    yq = ys[idx]
                    by_regime[q] = {
                        "n": len(idx),
                        "acc": float(yq.mean()),
                        "mobilenet_auroc": auroc(yq, sig_map["B0_mobilenet_clean"][idx]),
                        "tenengrad_auroc": auroc(yq, sig_map["B1b_tenengrad_cgdiqa"][idx]),
                        "native_conf_auroc": auroc(yq, sig_map["B2_native_conf"][idx]),
                        "na_fixed_tta_auroc": auroc(yq, sig_map["B3c_na_fixed_tta_bin"][idx]),
                        "na_t2_auroc": auroc(yq, sig_map["OUR_na_codh_t2_fast"][idx]),
                        "na_t4_auroc": auroc(yq, sig_map["OUR_na_codh_t4_bin"][idx]),
                        "hybrid_stream_auroc": auroc(yq, sig_map["OUR_hybrid_stream_t4"][idx]),
                    }

        n_exact_fp = int(sum(r["readers"][rname]["null_exact_fp"] for r in test_recs))
        n_fp_nonflat = int(sum(1 for r in test_recs if r["readers"][rname]["null_exact_fp"] == 1 and r["is_flat_0q"] == 0))
        n_soft_fp = int(sum(1 for r in test_recs if r["readers"][rname]["pred"] and r["readers"][rname]["null_ned"] < 1.0))

        out[rname] = {
            "n_fields": int(len(ys)),
            "active_clusters": int(len(set(clusters))),
            "accuracy": float(ys.mean()),
            "n_correct": int(ys.sum()),
            "n_errors": int(len(ys) - ys.sum()),
            "hc_n": int(hc_mask.sum()),
            "hc_errors": int(len(hc_ys) - hc_ys.sum()),
            "null_exact_fixed_points": n_exact_fp,
            "null_exact_fp_nonflat": n_fp_nonflat,
            "null_soft_overlaps": n_soft_fp,
            "metrics": metrics_tbl,
            "contrasts": contrasts,
            "by_regime": by_regime,
        }

    apply_family_multiplicity(contrasts_by_reader, readers)
    return out, sup_models


def evaluate_suite_H3_transfer_and_guard(dev_recs: List[dict], test_recs: List[dict], sup_models: dict, readers: Sequence[str]):
    """Evaluate Capability-Drop Circuit-Breaker + Guarded Threshold Transfer across all 10 directed pairs."""
    cb_pairs = []
    for src, tgt, ptype in DIRECTED_PAIRS:
        if src not in readers or tgt not in readers:
            continue
        s_y = np.array([r["readers"][src]["correct"] for r in test_recs], dtype=int)
        t_y = np.array([r["readers"][tgt]["correct"] for r in test_recs], dtype=int)
        s_h = np.array([r["readers"][src]["h_opt_bin"] for r in test_recs], dtype=float)
        t_h = np.array([r["readers"][tgt]["h_opt_bin"] for r in test_recs], dtype=float)
        s_h2 = np.array([r["readers"][src]["step2_bin"] for r in test_recs], dtype=float)
        t_h2 = np.array([r["readers"][tgt]["step2_bin"] for r in test_recs], dtype=float)
        s_c = np.array([r["readers"][src]["conf"] for r in test_recs], dtype=float)
        t_c = np.array([r["readers"][tgt]["conf"] for r in test_recs], dtype=float)
        d_acc = float(t_y.mean() - s_y.mean())
        is_degrading = int(d_acc < -0.05)
        cb_t4 = capability_drop_circuit_breaker(s_h, t_h, min_delta=-0.02)
        cb_t2 = capability_drop_circuit_breaker(s_h2, t_h2, min_delta=-0.02)
        cb_conf = capability_drop_circuit_breaker(s_c, t_c, min_delta=-0.02)
        cb_pairs.append({
            "src": src, "tgt": tgt, "pair_type": ptype,
            "src_acc": float(s_y.mean()), "tgt_acc": float(t_y.mean()),
            "delta_acc": d_acc, "true_degrading": is_degrading,
            "cb_t4": cb_t4, "cb_t2": cb_t2, "cb_conf": cb_conf,
        })

    def cb_stats(key):
        deg = [p for p in cb_pairs if p["true_degrading"] == 1]
        pres = [p for p in cb_pairs if p["true_degrading"] == 0]
        tp = sum(p[key]["halted"] for p in deg)
        fp = sum(p[key]["halted"] for p in pres)
        return {
            "degrading_detected": tp, "degrading_total": len(deg),
            "false_halts_on_preserving": fp, "preserving_total": len(pres),
            "accuracy": float((tp + len(pres) - fp) / len(cb_pairs)) if cb_pairs else float("nan"),
        }

    results = {
        "circuit_breaker": {
            "pairs": cb_pairs,
            "summary": {
                "na_codh_t4": cb_stats("cb_t4"),
                "na_codh_t2": cb_stats("cb_t2"),
                "native_conf": cb_stats("cb_conf"),
            },
        }
    }

    for alpha in (0.05, 0.10):
        a_key = f"alpha_{alpha:.2f}"
        pair_res = []
        for src, tgt, ptype in DIRECTED_PAIRS:
            if src not in readers or tgt not in readers:
                continue
            s_dev_y = np.array([r["readers"][src]["correct"] for r in dev_recs], dtype=int)
            t_test_y = np.array([r["readers"][tgt]["correct"] for r in test_recs], dtype=int)
            s_test_y = np.array([r["readers"][src]["correct"] for r in test_recs], dtype=int)
            agree_test = np.array([
                r["readers"][src]["pred"] == r["readers"][tgt]["pred"] and bool(r["readers"][src]["pred"])
                for r in test_recs
            ], dtype=bool)
            cb = capability_drop_circuit_breaker(
                [r["readers"][src]["h_opt_bin"] for r in test_recs],
                [r["readers"][tgt]["h_opt_bin"] for r in test_recs],
                min_delta=-0.02,
            )

            _, gb_src = sup_models[src]
            X_s_dev = build_msce_features(dev_recs, src)
            X_s_test = build_msce_features(test_recs, src)
            X_t_test = build_msce_features(test_recs, tgt)

            methods = {
                "native_conf": (
                    np.array([r["readers"][src]["conf"] for r in dev_recs]),
                    np.array([r["readers"][src]["conf"] for r in test_recs]),
                    np.array([r["readers"][tgt]["conf"] for r in test_recs]),
                ),
                "na_fixed_tta_bin": (
                    np.array([r["readers"][src]["tta_sim_bin"] for r in dev_recs]),
                    np.array([r["readers"][src]["tta_sim_bin"] for r in test_recs]),
                    np.array([r["readers"][tgt]["tta_sim_bin"] for r in test_recs]),
                ),
                "oov_msce_gbdt": (
                    gb_src.predict_proba(X_s_dev),
                    gb_src.predict_proba(X_s_test),
                    gb_src.predict_proba(X_t_test),
                ),
                "na_codh_t4_bin": (
                    np.array([r["readers"][src]["h_opt_bin"] for r in dev_recs]),
                    np.array([r["readers"][src]["h_opt_bin"] for r in test_recs]),
                    np.array([r["readers"][tgt]["h_opt_bin"] for r in test_recs]),
                ),
                "na_codh_t2_fast": (
                    np.array([r["readers"][src]["step2_bin"] for r in dev_recs]),
                    np.array([r["readers"][src]["step2_bin"] for r in test_recs]),
                    np.array([r["readers"][tgt]["step2_bin"] for r in test_recs]),
                ),
            }

            row = {
                "src": src, "tgt": tgt, "pair_type": ptype,
                "src_test_acc": float(s_test_y.mean()),
                "tgt_test_acc": float(t_test_y.mean()),
                "capability_regime": "preserving_or_upgrade" if float(t_test_y.mean() - s_test_y.mean()) >= -0.05 else "degrading",
                "cb_halted": int(cb["halted"]),
                "agreed_anchors": int(agree_test.sum()),
                "methods": {},
            }
            for mname, (s_dev, s_tst, t_tst) in methods.items():
                tau_src = fit_risk_threshold(s_dev, s_dev_y, alpha=alpha, min_accept=12)
                sm = s_tst >= tau_src
                rm = t_tst >= tau_src
                tau_uq = uqmt_transfer_threshold(tau_src, s_tst, t_tst)
                qm = t_tst >= tau_uq
                tau_ua = uaha_transfer_threshold(tau_src, s_tst, t_tst, agree_test)
                um = t_tst >= tau_ua
                # Guarded UAHA: abstains (halted -> trigger labeled recalibration) if CB trips!
                gm = np.zeros_like(um) if cb["halted"] else um

                def summarize(mask, y_vec):
                    acc_n = int(mask.sum())
                    cov = float(mask.mean())
                    risk = float(np.mean(1 - y_vec[mask])) if acc_n > 0 else 0.0
                    viol = max(0.0, risk - alpha) if acc_n > 0 else 0.0
                    return {"accepted": acc_n, "cov": cov, "risk": risk, "violation": viol, "collapsed": int(acc_n == 0)}

                row["methods"][mname] = {
                    "src_tau": tau_src,
                    "src_test": summarize(sm, s_test_y),
                    "raw_transfer": summarize(rm, t_test_y),
                    "uqmt": summarize(qm, t_test_y),
                    "uaha": summarize(um, t_test_y),
                    "guarded_uaha": summarize(gm, t_test_y),
                }
            pair_res.append(row)

        summary = {}
        for group_name, pred_fn in (
            ("all_pairs", lambda p: True),
            ("same_family", lambda p: p["pair_type"] == "same_family_upgrade"),
            ("cross_architecture", lambda p: p["pair_type"] == "cross_architecture"),
            ("capability_preserving", lambda p: p["capability_regime"] == "preserving_or_upgrade"),
            ("capability_degrading", lambda p: p["capability_regime"] == "degrading"),
        ):
            grp = [p for p in pair_res if pred_fn(p)]
            if not grp:
                continue
            g_sum = {}
            for mname in ("native_conf", "na_fixed_tta_bin", "oov_msce_gbdt", "na_codh_t4_bin", "na_codh_t2_fast"):
                for pol in ("raw_transfer", "uqmt", "uaha", "guarded_uaha"):
                    key = f"{mname}__{pol}"
                    items = [p["methods"][mname][pol] for p in grp]
                    non_coll = [x for x in items if not x["collapsed"]]
                    g_sum[key] = {
                        "n_pairs": len(items),
                        "collapsed_or_halted": sum(x["collapsed"] for x in items),
                        "mean_cov": float(np.mean([x["cov"] for x in items])),
                        "mean_risk_non_collapsed": float(np.mean([x["risk"] for x in non_coll])) if non_coll else float("nan"),
                        "mean_violation": float(np.mean([x["violation"] for x in items])),
                        "max_violation": float(np.max([x["violation"] for x in items])),
                        "mean_safe_cov_tol2pp": float(np.mean([x["cov"] if (not x["collapsed"] and x["risk"] <= alpha + 0.02) else 0.0 for x in items])),
                    }
            summary[group_name] = g_sum
        results[a_key] = {"pairs": pair_res, "summary": summary}
    return results


def evaluate_suite_H4_triage(test_recs: List[dict], cluster_key: str, readers: Sequence[str], boot_draws: int = 5000):
    """Evaluate BOTH:
    (A) PRIMARY: Full Observable Unlabeled Disagreement Queue (ALL pred_old != pred_new, INCLUDING E->E'!)
        directly integrating with DISCERN (Balachandran 2026) label-budget auditing across 10 directed queues!
    (B) SECONDARY DIAGNOSTIC: Clean 2-way (C->E vs E->C) across 8 UNIQUE unordered pairs (no mirror double-counting!).
    """
    # --- (A) PRIMARY: Full 3-way {C->E, E->C, E->E'} Observable Disagreement Queue ---
    full_queue = []
    for src, tgt, ptype in DIRECTED_PAIRS:
        if src not in readers or tgt not in readers:
            continue
        src_acc_all = float(np.mean([r["readers"][src]["correct"] for r in test_recs]))
        tgt_acc_all = float(np.mean([r["readers"][tgt]["correct"] for r in test_recs]))
        cap_regime = "preserving_or_upgrade" if (tgt_acc_all - src_acc_all) >= -0.05 else "degrading"
        dis_idx = [i for i, r in enumerate(test_recs) if r["readers"][src]["pred"] != r["readers"][tgt]["pred"]]
        if len(dis_idx) < 5:
            continue
        y_ce = np.array([1 if (test_recs[i]["readers"][src]["correct"] == 1 and test_recs[i]["readers"][tgt]["correct"] == 0) else 0 for i in dis_idx], dtype=int)
        n_ce = int(y_ce.sum())
        n_ec = int(sum(1 for i in dis_idx if test_recs[i]["readers"][src]["correct"] == 0 and test_recs[i]["readers"][tgt]["correct"] == 1))
        n_ee = len(dis_idx) - n_ce - n_ec
        cl_dis = [test_recs[i][cluster_key] for i in dis_idx]
        if n_ce < 2 or n_ce == len(dis_idx):
            full_queue.append({
                "src": src, "tgt": tgt, "pair_type": ptype, "capability_regime": cap_regime,
                "n_disagreements": len(dis_idx), "n_ce": n_ce, "n_ec": n_ec, "n_ee": n_ee,
                "ee_fraction": float(n_ee / len(dis_idx)), "status": "too_sparse",
            })
            continue

        def gv(rn, k):
            return np.array([test_recs[i]["readers"][rn][k] for i in dis_idx], dtype=float)

        co, cn = gv(src, "conf"), gv(tgt, "conf")
        to, tn = gv(src, "tta_sim_bin"), gv(tgt, "tta_sim_bin")
        ho, hn = gv(src, "h_opt_bin"), gv(tgt, "h_opt_bin")
        ho2, hn2 = gv(src, "step2_bin"), gv(tgt, "step2_bin")

        scorers = {
            "diff_conf": co - cn,
            "j_conf": j_codh_triage_score(co, cn),
            "old_conf": co,
            "old_h_opt": ho,
            "diff_na_tta": to - tn,
            "j_na_tta": j_codh_triage_score(to, tn),
            "delta_codh_t4": ho - hn,
            "j_codh_t4": j_codh_triage_score(ho, hn),
            "j_codh_t2_fast": j_codh_triage_score(ho2, hn2),
        }

        base_rate = float(n_ce / len(dis_idx))
        metrics = {}
        for mname, sc in scorers.items():
            # Tie-averaged Recall@k and Precision@k via expected ranks!
            n_d = len(y_ce)
            order = np.argsort(-sc, kind="mergesort")
            s_s, y_s = sc[order], y_ce[order].astype(float)
            chg = np.empty(n_d + 1, dtype=bool); chg[0] = True; chg[1:n_d] = s_s[1:] != s_s[:-1]; chg[n_d] = True
            starts = np.flatnonzero(chg)
            exp_y = np.empty(n_d, dtype=float)
            for g in range(len(starts) - 1):
                exp_y[starts[g]:starts[g+1]] = float(np.mean(y_s[starts[g]:starts[g+1]]))
            rec_at = {}
            prec_at = {}
            for pct in (10, 20, 30):
                k = max(1, int(round((pct / 100.0) * n_d)))
                exp_tp = float(np.sum(exp_y[:k]))
                rec_at[f"r{pct}"] = exp_tp / n_ce
                prec_at[f"p{pct}"] = exp_tp / k
            metrics[mname] = {
                "pr_auc": pr_auc(y_ce, sc),
                "auroc": auroc(y_ce, sc),
                "lift_at_20": float(prec_at["p20"] / base_rate) if base_rate > 0 else float("nan"),
                **rec_at, **prec_at,
            }

        boot_j4_vs_dconf_ap = paired_cluster_bootstrap(y_ce, scorers["j_codh_t4"], scorers["diff_conf"], cl_dis, pr_auc, draws=boot_draws)
        boot_j4_vs_jconf_ap = paired_cluster_bootstrap(y_ce, scorers["j_codh_t4"], scorers["j_conf"], cl_dis, pr_auc, draws=boot_draws)
        boot_j4_vs_oldconf_ap = paired_cluster_bootstrap(y_ce, scorers["j_codh_t4"], scorers["old_conf"], cl_dis, pr_auc, draws=boot_draws)
        boot_j4_vs_oldh_ap = paired_cluster_bootstrap(y_ce, scorers["j_codh_t4"], scorers["old_h_opt"], cl_dis, pr_auc, draws=boot_draws)
        boot_j4_vs_jtta_ap = paired_cluster_bootstrap(y_ce, scorers["j_codh_t4"], scorers["j_na_tta"], cl_dis, pr_auc, draws=boot_draws)
        boot_j2_vs_jconf_ap = paired_cluster_bootstrap(y_ce, scorers["j_codh_t2_fast"], scorers["j_conf"], cl_dis, pr_auc, draws=boot_draws)
        boot_j4_vs_jconf_auc = paired_cluster_bootstrap(y_ce, scorers["j_codh_t4"], scorers["j_conf"], cl_dis, auroc, draws=boot_draws)

        full_queue.append({
            "src": src, "tgt": tgt, "pair_type": ptype, "capability_regime": cap_regime,
            "n_disagreements": len(dis_idx), "n_ce": n_ce, "n_ec": n_ec, "n_ee": n_ee,
            "ee_fraction": float(n_ee / len(dis_idx)),
            "uniform_discern_base_rate": base_rate,
            "metrics": metrics,
            "boot_j4_vs_diff_conf_ap": boot_j4_vs_dconf_ap,
            "boot_j4_vs_j_conf_ap": boot_j4_vs_jconf_ap,
            "boot_j4_vs_old_conf_ap": boot_j4_vs_oldconf_ap,
            "boot_j4_vs_old_h_ap": boot_j4_vs_oldh_ap,
            "boot_j4_vs_j_na_tta_ap": boot_j4_vs_jtta_ap,
            "boot_j2_vs_j_conf_ap": boot_j2_vs_jconf_ap,
            "boot_j4_vs_j_conf_auroc": boot_j4_vs_jconf_auc,
        })

    # Family-wise multiplicity control across ALL full-queue bootstrap families (100% coverage)!
    for bkey in (
        "boot_j4_vs_diff_conf_ap", "boot_j4_vs_j_conf_ap",
        "boot_j4_vs_old_conf_ap", "boot_j4_vs_old_h_ap",
        "boot_j4_vs_j_na_tta_ap", "boot_j2_vs_j_conf_ap", "boot_j4_vs_j_conf_auroc",
    ):
        valid_rows = [row for row in full_queue if bkey in row]
        pvals = [row[bkey]["p_two_sided"] for row in valid_rows]
        for row, hp, qp in zip(valid_rows, holm_bonferroni(pvals), bh_fdr(pvals)):
            row[bkey]["p_holm"] = hp
            row[bkey]["q_bh_fdr"] = qp

    # --- (B) SECONDARY DIAGNOSTIC: 8 UNIQUE Unordered Pairs (2-way C->E vs E->C, zero double-counting!) ---
    unique_2way = []
    for src, tgt, ptype in UNIQUE_PAIRS:
        if src not in readers or tgt not in readers:
            continue
        agree = np.array([
            r["readers"][src]["pred"] == r["readers"][tgt]["pred"] and bool(r["readers"][src]["pred"])
            for r in test_recs
        ], dtype=bool)
        dis_idx = [i for i, r in enumerate(test_recs) if r["readers"][src]["pred"] != r["readers"][tgt]["pred"] and r["readers"][src]["correct"] != r["readers"][tgt]["correct"]]
        y_reg = np.array([1 if (test_recs[i]["readers"][src]["correct"] == 1 and test_recs[i]["readers"][tgt]["correct"] == 0) else 0 for i in dis_idx], dtype=int)
        n_reg = int(y_reg.sum())
        n_rec = int(len(y_reg) - n_reg)
        if n_reg < 2 or n_rec < 2:
            unique_2way.append({"src": src, "tgt": tgt, "pair_type": ptype, "n_reg": n_reg, "n_rec": n_rec, "status": "too_sparse"})
            continue
        cl_d = [test_recs[i][cluster_key] for i in dis_idx]
        idx_a = np.asarray(dis_idx, dtype=int)

        def gv_all(rn, k):
            return np.array([r["readers"][rn][k] for r in test_recs], dtype=float)

        dc_raw, _, _ = delta_codh_scores(gv_all(src, "conf"), gv_all(tgt, "conf"), agree)
        dt_raw, _, _ = delta_codh_scores(gv_all(src, "tta_sim_bin"), gv_all(tgt, "tta_sim_bin"), agree)
        dh_raw, dh_cen, cap_shift = delta_codh_scores(gv_all(src, "h_opt_bin"), gv_all(tgt, "h_opt_bin"), agree)
        dh2_raw, _, _ = delta_codh_scores(gv_all(src, "step2_bin"), gv_all(tgt, "step2_bin"), agree)

        sc_map = {
            "diff_conf": dc_raw[idx_a],
            "diff_na_tta_bin": dt_raw[idx_a],
            "delta_codh_t4_raw": dh_raw[idx_a],
            "delta_codh_t4_cen": dh_cen[idx_a],
            "delta_codh_t2_raw": dh2_raw[idx_a],
        }
        mt = {
            k: {
                "auroc": auroc(y_reg, v),
                "zero_cut_acc": float(np.mean((v > 0.0) == (y_reg == 1))),
            }
            for k, v in sc_map.items()
        }
        unique_2way.append({
            "src": src, "tgt": tgt, "pair_type": ptype,
            "n_reg": n_reg, "n_rec": n_rec, "cap_shift_h_opt": cap_shift,
            "metrics": mt,
            "boot_t4_vs_conf": paired_cluster_bootstrap(y_reg, sc_map["delta_codh_t4_raw"], sc_map["diff_conf"], cl_d, auroc, draws=boot_draws),
            "boot_t4_vs_na_tta": paired_cluster_bootstrap(y_reg, sc_map["delta_codh_t4_raw"], sc_map["diff_na_tta_bin"], cl_d, auroc, draws=boot_draws),
        })

    for bkey in ("boot_t4_vs_conf", "boot_t4_vs_na_tta"):
        vrows = [row for row in unique_2way if bkey in row]
        pvals = [row[bkey]["p_two_sided"] for row in vrows]
        for row, hp, qp in zip(vrows, holm_bonferroni(pvals), bh_fdr(pvals)):
            row[bkey]["p_holm"] = hp
            row[bkey]["q_bh_fdr"] = qp

    return {"full_observable_3way_queue": full_queue, "unique_8_pairs_2way_diagnostic": unique_2way}


def evaluate_H5_mechanisms(test_recs: List[dict], rdata: Dict[str, dict], truth_key: str = "gt"):
    """Mechanistic ablations & residual taxonomy (reporting negative/falsified findings transparently)."""
    clip_summary = {}
    for rname, payload in rdata.items():
        ca = payload.get("clip_ablation")
        if not ca:
            continue
        broken = [x for x in ca if x["orig_correct"] == 1 and x["clip_correct"] == 0]
        if broken:
            drop_opt = np.array([x["orig_h_opt"] - x["clip_h_opt"] for x in broken])
            drop_bnd = np.array([x["orig_h_bnd"] - x["clip_h_bnd"] for x in broken])
            try:
                _, pval = wilcoxon(drop_bnd - drop_opt)
            except ValueError:
                pval = float("nan")
            clip_summary[rname] = {
                "total_clipped_tested": len(ca),
                "orig_correct_clipped_broken": len(broken),
                "mean_drop_h_opt": float(drop_opt.mean()),
                "mean_drop_h_bnd": float(drop_bnd.mean()),
                "frac_bnd_drops_more": float(np.mean(drop_bnd > drop_opt)),
                "wilcoxon_p": float(pval),
                "mean_clip_native_conf": float(np.mean([x["clip_conf"] for x in broken])),
            }

    residual_taxonomy = {}
    for rname in READERS:
        if rname not in rdata:
            continue
        tot_err = hi_err = 0
        mech_all, mech_hi = Counter(), Counter()
        for r in test_recs:
            rd = r["readers"][rname]
            if rd["correct"] == 0:
                tot_err += 1
                m = classify_error_mechanism(r[truth_key], rd["pred"])
                mech_all[m] += 1
                if rd["h_opt_bin"] >= 0.65:
                    hi_err += 1
                    mech_hi[m] += 1
        non_opt = sum(
            mech_hi[k] for k in (
                "cross_script_homoglyph", "case_only", "whitespace_only",
                "punctuation_or_case", "homoglyph_confusion", "date_format_parser_mismatch",
            )
        )
        lo, hi = wilson_ci(non_opt, hi_err) if hi_err > 0 else (0.0, 0.0)
        residual_taxonomy[rname] = {
            "total_errors": tot_err,
            "high_headroom_errors_ge_065": hi_err,
            "high_headroom_err_rate_of_errors": float(hi_err / tot_err) if tot_err else 0.0,
            "non_optical_in_high_headroom": non_opt,
            "non_optical_fraction": float(non_opt / hi_err) if hi_err else 0.0,
            "non_optical_wilson_95": [lo, hi],
            "high_headroom_breakdown": dict(mech_hi),
            "all_errors_breakdown": dict(mech_all),
        }

    blur_norm_ablation = {}
    for rname in ("rapid_v5", "pp_v6", "tesseract_v5"):
        if rname in rdata and rdata[rname].get("raw_blur_ablation"):
            rb_map = rdata[rname]["raw_blur_ablation"]
            ys, s_norm, s_raw, cl = [], [], [], []
            for r in test_recs:
                k = str(r["idx"])
                if k in rb_map:
                    ys.append(r["readers"][rname]["correct"])
                    s_norm.append(r["readers"][rname]["blur"])
                    s_raw.append(rb_map[k])
                    cl.append(r["pid"])
            blur_norm_ablation[rname] = {
                "n": len(ys),
                "stroke_norm_auroc": auroc(ys, s_norm),
                "raw_pixel_auroc": auroc(ys, s_raw),
                "boot_diff_auroc": paired_cluster_bootstrap(ys, s_norm, s_raw, cl, auroc, draws=3000),
            }
    if blur_norm_ablation:
        bkeys = sorted(blur_norm_ablation.keys())
        bp = [blur_norm_ablation[k]["boot_diff_auroc"]["p_two_sided"] for k in bkeys]
        for k, hp, qp in zip(bkeys, holm_bonferroni(bp), bh_fdr(bp)):
            blur_norm_ablation[k]["boot_diff_auroc"]["p_holm"] = hp
            blur_norm_ablation[k]["boot_diff_auroc"]["q_bh_fdr"] = qp

    return {"box_clipping_causal": clip_summary, "residual_taxonomy": residual_taxonomy, "blur_normalization_ablation": blur_norm_ablation}


def evaluate_m20_end_to_end_and_se10(m20_meta: dict, m20_rdata: Dict[str, dict]):
    """Capture-level eKYC pipeline on all 720 locked G13 captures with apples-to-apples presence baselines + SE.10 audit."""
    cap_meta = m20_meta["capture_meta"]
    frecords = m20_meta["field_records"]

    by_cap_role = defaultdict(list)
    for fr in frecords:
        if fr["split"] == "conf":
            by_cap_role[(fr["capture_idx"], fr["role"])].append(fr)

    T_OLD = 0.8693748584397717
    T_NEW = 0.9018063934947688

    conf_shared = [fr["fidx"] for fr in frecords if fr["split"] == "conf" and fr["box_owner"] == "shared"]
    v5_pf = m20_rdata["rapid_v5"]["per_field"]
    v6_pf = m20_rdata["pp_v6"]["per_field"]
    ag_mask = np.array([v5_pf[i]["pred"] == v6_pf[i]["pred"] and bool(v5_pf[i]["pred"]) for i in conf_shared], dtype=bool)
    v5_h = np.array([0.0 if v5_pf[i].get("null_exact_fp", 0) else v5_pf[i]["h_opt"] for i in conf_shared])
    v6_h = np.array([0.0 if v6_pf[i].get("null_exact_fp", 0) else v6_pf[i]["h_opt"] for i in conf_shared])
    cap_shift_m20 = float(np.median(v6_h[ag_mask] - v5_h[ag_mask])) if ag_mask.sum() >= 5 else 0.0

    se10_hidden = []
    se10_marginal = []
    cap_rows = {"rapid-v5": [], "pp-v6-medium": []}

    for cm in cap_meta:
        cidx = cm["capture_idx"]
        g5 = cm["g13"]["rapid-v5"]
        g6 = cm["g13"]["pp-v6-medium"]
        cp5 = bool(g5["gates"]["combined"] and g5["all_present"])
        cp6 = bool(g6["gates"]["combined"] and g6["all_present"])

        def cap_min_signals(rname, arm_key):
            c_vals, t_vals = [], []
            for role in cm["eligible_roles"]:
                cands = by_cap_role.get((cidx, role), [])
                chosen = None
                for fr in cands:
                    if arm_key == "rapid-v5" and fr["box_owner"] in ("shared", "rapid-v5_only"):
                        chosen = fr; break
                    if arm_key == "pp-v6-medium" and fr["box_owner"] in ("shared", "pp-v6_only"):
                        chosen = fr; break
                if chosen is not None:
                    pf = m20_rdata[rname]["per_field"][chosen["fidx"]]
                    nb = 0.0 if pf.get("null_exact_fp", 0) else 1.0
                    c_vals.append(nb * float(pf["h_opt"]))
                    t_vals.append(nb * float(pf["tta_sim"]))
                else:
                    c_vals.append(0.0)
                    t_vals.append(0.0)
            return (float(min(c_vals)) if c_vals else 0.0, float(min(t_vals)) if t_vals else 0.0)

        c5_h, c5_t = cap_min_signals("rapid_v5", "rapid-v5")
        c6_h, c6_t = cap_min_signals("pp_v6", "pp-v6-medium")
        cap_rows["rapid-v5"].append((cm["physical_id"], g5["all_correct"], g5["confidence"], int(g5["all_present"]), c5_h, c5_t, int(cp5), cm["mobilenet_clean"]))
        cap_rows["pp-v6-medium"].append((cm["physical_id"], g6["all_correct"], g6["confidence"], int(g6["all_present"]), c6_h, c6_t, int(cp6), cm["mobilenet_clean"]))

        is_hidden = cp5 and cp6 and (g5["all_correct"] == 1) and (g6["all_correct"] == 0)
        is_marginal = cp6 and (g6["all_correct"] == 0) and (g6["confidence"] >= T_OLD) and (g6["confidence"] < T_NEW)

        if is_hidden or is_marginal:
            role_profiles = {}
            for role in cm["eligible_roles"]:
                if g6["fields"][role]["status"] != "correct":
                    cands = by_cap_role.get((cidx, role), [])
                    f5 = next((fr for fr in cands if fr["box_owner"] in ("shared", "rapid-v5_only")), None)
                    f6 = next((fr for fr in cands if fr["box_owner"] in ("shared", "pp-v6_only")), None)
                    p5 = m20_rdata["rapid_v5"]["per_field"][f5["fidx"]] if f5 else None
                    p6 = m20_rdata["pp_v6"]["per_field"][f6["fidx"]] if f6 else None
                    mech = classify_error_mechanism(str(f6["truth_norm"]) if f6 else "", str(g6["fields"][role]["pred_val"] or ""))
                    other_acc = {}
                    if f6:
                        for rr in ("rapid_v4", "easyocr_en_g2", "tesseract_v5"):
                            if rr in m20_rdata:
                                rp = m20_rdata[rr]["per_field"][f6["fidx"]]
                                nb = 0.0 if rp.get("null_exact_fp", 0) else 1.0
                                other_acc[rr] = {"correct": rp["correct"], "h_opt_bin": round(nb * float(rp["h_opt"]), 4)}
                    p5_h = (0.0 if p5.get("null_exact_fp", 0) else float(p5["h_opt"])) if p5 else None
                    p6_h = (0.0 if p6.get("null_exact_fp", 0) else float(p6["h_opt"])) if p6 else None
                    dh_raw = (p5_h - p6_h) if (p5_h is not None and p6_h is not None) else None
                    j_score = (p5_h * (1.0 - p6_h)) if (p5_h is not None and p6_h is not None) else None
                    role_profiles[role] = {
                        "error_mechanism": mech,
                        "box_owner_v6": f6["box_owner"] if f6 else None,
                        "v5_h_opt_bin": round(p5_h, 4) if p5_h is not None else None,
                        "v6_h_opt_bin": round(p6_h, 4) if p6_h is not None else None,
                        "v6_h_bnd": round(p6["bnd_sim"], 4) if p6 else None,
                        "v6_tta_sim": round(p6["tta_sim"], 4) if p6 else None,
                        "v5_tok_conf": round(p5["conf"], 4) if p5 else None,
                        "v6_tok_conf": round(p6["conf"], 4) if p6 else None,
                        "delta_codh_raw": round(dh_raw, 4) if dh_raw is not None else None,
                        "j_codh_score": round(j_score, 4) if j_score is not None else None,
                        "diff_tok_conf": round(p5["conf"] - p6["conf"], 4) if (p5 and p6) else None,
                        "other_readers": other_acc,
                    }
            ev = {
                "document_type": cm["document_type"],
                "modality": cm["modality"],
                "g6_doc_conf": round(g6["confidence"], 4),
                "g5_doc_conf": round(g5["confidence"], 4),
                "cap_min_codh_v5": round(c5_h, 4),
                "cap_min_codh_v6": round(c6_h, 4),
                "roles": role_profiles,
            }
            if is_hidden:
                se10_hidden.append(ev)
            if is_marginal:
                se10_marginal.append(ev)

    cap_summary = {}
    for arm_name, rows in cap_rows.items():
        pids = [x[0] for x in rows]
        ys = np.array([x[1] for x in rows], dtype=int)
        dconf = np.array([x[2] for x in rows], dtype=float)
        all_pres = np.array([x[3] for x in rows], dtype=float)
        pres_conf = all_pres * dconf
        ccodh = np.array([x[4] for x in rows], dtype=float)
        ctta = np.array([x[5] for x in rows], dtype=float)
        cp = np.array([x[6] for x in rows], dtype=int)
        mob = np.array([x[7] for x in rows], dtype=float)
        cp_idx = np.where(cp == 1)[0]
        cap_summary[arm_name] = {
            "all_720": {
                "acc": float(ys.mean()),
                "mobilenet_auroc": auroc(ys, mob),
                "ungated_doc_conf_auroc": auroc(ys, dconf),
                "ungated_doc_conf_aurc": aurc(ys, dconf),
                "zero_probe_all_present_auroc": auroc(ys, all_pres),
                "zero_probe_all_present_aurc": aurc(ys, all_pres),
                "presence_x_doc_conf_auroc": auroc(ys, pres_conf),
                "presence_x_doc_conf_aurc": aurc(ys, pres_conf),
                "cap_min_na_tta_auroc": auroc(ys, ctta),
                "cap_min_na_tta_aurc": aurc(ys, ctta),
                "cap_min_na_codh_auroc": auroc(ys, ccodh),
                "cap_min_na_codh_aurc": aurc(ys, ccodh),
                "boot_cap_codh_vs_pres_x_conf_auroc": paired_cluster_bootstrap(ys, ccodh, pres_conf, pids, auroc, draws=5000),
                "boot_cap_codh_vs_pres_x_conf_aurc": paired_cluster_bootstrap(ys, ccodh, pres_conf, pids, aurc, draws=5000),
            },
            "common_plus_presence_subset": {
                "n": int(len(cp_idx)),
                "errors": int(len(cp_idx) - ys[cp_idx].sum()),
                "doc_conf_auroc": auroc(ys[cp_idx], dconf[cp_idx]),
                "cap_min_na_tta_auroc": auroc(ys[cp_idx], ctta[cp_idx]),
                "cap_min_na_codh_auroc": auroc(ys[cp_idx], ccodh[cp_idx]),
                "boot_codh_vs_conf_auroc": paired_cluster_bootstrap(
                    ys[cp_idx], ccodh[cp_idx], dconf[cp_idx], [pids[i] for i in cp_idx], auroc, draws=5000
                ),
            },
        }

    # Family-wise multiplicity control across the 2 capture-level arms (100% bootstrap coverage)
    arms = list(cap_summary.keys())
    for sec, bk in (("all_720", "boot_cap_codh_vs_pres_x_conf_auroc"), ("all_720", "boot_cap_codh_vs_pres_x_conf_aurc"), ("common_plus_presence_subset", "boot_codh_vs_conf_auroc")):
        pvals = [cap_summary[a][sec][bk]["p_two_sided"] for a in arms]
        for a, hp, qp in zip(arms, holm_bonferroni(pvals), bh_fdr(pvals)):
            cap_summary[a][sec][bk]["p_holm"] = hp
            cap_summary[a][sec][bk]["q_bh_fdr"] = qp

    return {
        "m20_cap_shift_h_opt": cap_shift_m20,
        "capture_level": cap_summary,
        "se10_hidden_regressions_count": len(se10_hidden),
        "se10_marginal_count": len(se10_marginal),
        "se10_hidden_forensic": se10_hidden,
        "se10_marginal_forensic": se10_marginal,
    }


def evaluate_cross_dataset_transfer(m519_dev, m519_test, m20_dev, m20_conf, readers):
    """Zero-shot Cross-Dataset Threshold Transfer: M519-DEV -> M20-CONF and M20-DEV -> M519-TEST."""
    out = {}
    for direction, src_recs, tgt_recs in (
        ("M519_DEV_to_M20_CONF", m519_dev, m20_conf),
        ("M20_DEV_to_M519_TEST", m20_dev, m519_test),
    ):
        dir_out = {}
        for rname in readers:
            s_y = np.array([r["readers"][rname]["correct"] for r in src_recs], dtype=int)
            t_y = np.array([r["readers"][rname]["correct"] for r in tgt_recs], dtype=int)
            r_out = {}
            for alpha in (0.05, 0.10):
                a_out = {}
                for mname, key in (
                    ("native_conf", "conf"),
                    ("na_fixed_tta_bin", "tta_sim_bin"),
                    ("na_codh_t2_fast", "step2_bin"),
                    ("na_codh_t4_bin", "h_opt_bin"),
                ):
                    s_sc = np.array([r["readers"][rname][key] for r in src_recs], dtype=float)
                    t_sc = np.array([r["readers"][rname][key] for r in tgt_recs], dtype=float)
                    tau = fit_risk_threshold(s_sc, s_y, alpha=alpha, min_accept=12)
                    tm = t_sc >= tau
                    acc_n = int(tm.sum())
                    cov = float(tm.mean())
                    risk = float(np.mean(1 - t_y[tm])) if acc_n > 0 else 0.0
                    a_out[mname] = {"tau": tau, "tgt_cov": cov, "tgt_risk": risk, "violation": max(0.0, risk - alpha) if acc_n > 0 else 0.0, "collapsed": int(acc_n == 0)}
                r_out[f"alpha_{alpha:.2f}"] = a_out
            dir_out[rname] = r_out
        out[direction] = dir_out
    return out


def main():
    t0 = time.perf_counter()
    # === SUITE 1: M519-TEST ===
    m519_meta, m519_rdata = load_suite(LOCAL_M519, "m519_metadata.json")
    m519_readers = [r for r in READERS if r in m519_rdata]
    m519_all = attach_readers(m519_meta["records"], m519_rdata)
    m519_dev = [r for r in m519_all if r["split"] == "dev"]
    m519_test = [r for r in m519_all if r["split"] == "test"]
    print(f"Loaded Suite 1 M519: dev={len(m519_dev)} ({len({r['pid'] for r in m519_dev})} active/15), test={len(m519_test)} ({len({r['pid'] for r in m519_test})} active/35), readers={m519_readers}", flush=True)

    m519_h12, m519_sup = evaluate_suite_H1_H2(m519_dev, m519_test, "pid", m519_readers, boot_draws=5000, has_boundary=True, has_fixed_grids=False)
    m519_h3 = evaluate_suite_H3_transfer_and_guard(m519_dev, m519_test, m519_sup, m519_readers)
    m519_h4 = evaluate_suite_H4_triage(m519_test, "pid", m519_readers, boot_draws=5000)
    m519_h5 = evaluate_H5_mechanisms(m519_test, m519_rdata, truth_key="gt")

    result = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stage_g_remediated": True,
        "bootstrap_draws": 5000,
        "bootstrap_seed": 20261215,
        "min_minority_clusters": 10,
        "m519": {
            "dev_templates_split": len(m519_meta["dev_pids"]),
            "dev_templates_active": len({r["pid"] for r in m519_dev}),
            "test_templates_split": len(m519_meta["test_pids"]),
            "test_templates_active": len({r["pid"] for r in m519_test}),
            "dev_fields": len(m519_dev),
            "test_fields": len(m519_test),
            "readers": m519_readers,
            "latency_seconds": {r: m519_rdata[r]["wall_seconds"] for r in m519_readers},
            "h1_h2_field_prediction": m519_h12,
            "h3_transfer_and_circuit_breaker": m519_h3,
            "h4_regression_triage": m519_h4,
            "h5_mechanisms_and_ablations": m519_h5,
        },
    }

    # === SUITE 2: M20-CONF (Both 1,492 shared AND all 1,644 runtime crops!) ===
    if (LOCAL_M20 / "m20_metadata.json").exists() and all(
        (LOCAL_M20 / f"reader_{r}.json").exists() for r in ("rapid_v5", "pp_v6")
    ):
        m20_meta, m20_rdata = load_suite(LOCAL_M20, "m20_metadata.json")
        m20_readers = [r for r in READERS if r in m20_rdata]
        m20_all = attach_readers(m20_meta["field_records"], m20_rdata)
        m20_dev = [r for r in m20_all if r["split"] == "dev"]
        m20_conf_shared = [r for r in m20_all if r["split"] == "conf" and r["box_owner"] == "shared"]
        m20_conf_all = [r for r in m20_all if r["split"] == "conf"]
        print(f"Loaded Suite 2 M20: dev={len(m20_dev)} ({len({r['physical_id'] for r in m20_dev})} active IDs), conf_shared={len(m20_conf_shared)} ({len({r['physical_id'] for r in m20_conf_shared})} IDs), conf_all={len(m20_conf_all)} ({len({r['physical_id'] for r in m20_conf_all})} IDs)", flush=True)

        m20_h12_shared, m20_sup = evaluate_suite_H1_H2(m20_dev, m20_conf_shared, "physical_id", m20_readers, boot_draws=5000, has_boundary=True, has_fixed_grids=False)
        m20_h12_all, _ = evaluate_suite_H1_H2(m20_dev, m20_conf_all, "physical_id", m20_readers, boot_draws=5000, has_boundary=True, has_fixed_grids=False)
        m20_h3_shared = evaluate_suite_H3_transfer_and_guard(m20_dev, m20_conf_shared, m20_sup, m20_readers)
        m20_h3_all = evaluate_suite_H3_transfer_and_guard(m20_dev, m20_conf_all, m20_sup, m20_readers)
        m20_h4_shared = evaluate_suite_H4_triage(m20_conf_shared, "physical_id", m20_readers, boot_draws=5000)
        m20_h4_all = evaluate_suite_H4_triage(m20_conf_all, "physical_id", m20_readers, boot_draws=5000)
        m20_h5_shared = evaluate_H5_mechanisms(m20_conf_shared, m20_rdata, truth_key="truth_norm")
        m20_h5_all = evaluate_H5_mechanisms(m20_conf_all, m20_rdata, truth_key="truth_norm")
        m20_e2e = evaluate_m20_end_to_end_and_se10(m20_meta, m20_rdata)
        shared_readers = [r for r in m519_readers if r in m20_readers]
        xds = evaluate_cross_dataset_transfer(m519_dev, m519_test, m20_dev, m20_conf_shared, shared_readers)

        result["m20"] = {
            "sha_matches": m20_meta["sha_matches"],
            "dev_fields": len(m20_dev),
            "dev_active_ids": len({r["physical_id"] for r in m20_dev}),
            "conf_shared_fields": len(m20_conf_shared),
            "conf_shared_active_ids": len({r["physical_id"] for r in m20_conf_shared}),
            "conf_all_fields": len(m20_conf_all),
            "conf_all_active_ids": len({r["physical_id"] for r in m20_conf_all}),
            "readers": m20_readers,
            "latency_seconds": {r: m20_rdata[r]["wall_seconds"] for r in m20_readers},
            "h1_h2_field_prediction_shared": m20_h12_shared,
            "h1_h2_field_prediction_all_1644": m20_h12_all,
            "h3_transfer_and_circuit_breaker": m20_h3_shared,
            "h3_transfer_and_circuit_breaker_all_1644": m20_h3_all,
            "h4_regression_triage": m20_h4_shared,
            "h4_regression_triage_all_1644": m20_h4_all,
            "h5_residual_taxonomy": m20_h5_shared["residual_taxonomy"],
            "h5_residual_taxonomy_all_1644": m20_h5_all["residual_taxonomy"],
            "end_to_end_and_se10": m20_e2e,
        }
        result["cross_dataset_transfer"] = xds

    # === SUITE 3: M519-PROSP (100% Prospective Stage G Confirmatory Benchmark!) ===
    if (LOCAL_PROSP / "m519_prosp_metadata.json").exists():
        p_meta, p_rdata = load_suite(LOCAL_PROSP, "m519_prosp_metadata.json")
        p_readers = [r for r in READERS if r in p_rdata]
        if p_readers:
            p_all = attach_readers(p_meta["records"], p_rdata)
            print(f"Loaded Suite 3 M519-PROSP: fields={len(p_all)} ({len({r['pid'] for r in p_all})} active templates), readers={p_readers}", flush=True)
            p_h12, p_sup = evaluate_suite_H1_H2(m519_dev, p_all, "pid", p_readers, boot_draws=5000, has_boundary=False, has_fixed_grids=True)
            p_h3 = evaluate_suite_H3_transfer_and_guard(m519_dev, p_all, p_sup, p_readers)
            p_h4 = evaluate_suite_H4_triage(p_all, "pid", p_readers, boot_draws=5000)
            p_h5 = evaluate_H5_mechanisms(p_all, p_rdata, truth_key="gt")
            result["m519_prosp"] = {
                "test_templates_split": len(p_meta["test_pids"]),
                "test_templates_active": len({r["pid"] for r in p_all}),
                "prosp_fields": len(p_all),
                "readers": p_readers,
                "latency_seconds": {r: p_rdata[r]["wall_seconds"] for r in p_readers},
                "h1_h2_field_prediction": p_h12,
                "h3_transfer_and_circuit_breaker": p_h3,
                "h4_regression_triage": p_h4,
                "h5_residual_taxonomy": p_h5["residual_taxonomy"],
            }

    out_path = OUT_DIR / "confirmatory_novelty_aggregate.json"
    encoded = json.dumps(result, indent=2, sort_keys=True, allow_nan=True)
    out_path.write_text(encoded, encoding="utf-8")
    sha = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    print(f"Saved Stage G remediated aggregate JSON to {out_path} (SHA-256={sha[:16]}..., elapsed={time.perf_counter()-t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
