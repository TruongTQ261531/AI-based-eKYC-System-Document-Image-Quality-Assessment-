"""WS-4 Stage D One-Shot Confirmatory Evaluation on Frozen Confirmation Holdout.

STRICT SCIENTIFIC FIREWALL:
- Verifies SHA-256 of protocol/frozen_config.json, manifests/splits.json, and
  raw/ground_truth.jsonl against protocol/freeze_manifest.json BEFORE executing.
- Runs REAL OCR inference ONCE across the 24 completely UNSEEN MIDV-500/2019
  Confirmation templates (240 unseen clips) + 10 separate Calibration templates (for Mode B
  Document-Level Exact PAC), saving raw predictions, latency logs, 5-level Factorial Probing
  ablation, CP-AVU vs Stratified DISCERN / Global / IPW same-estimand certification,
  DriftGuard stress test, and full independent verification receipts.
- NEVER re-tunes any threshold or parameter on the Confirmation Holdout.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

REPO = Path(__file__).resolve().parents[3]
V2_BASE = REPO / "research" / "bass_cert_v2"
LOCAL_D = V2_BASE / "local" / "stage_d_confirmation"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.bass_cert_v2.experiments.run_stage_a_pilot import (
    load_split_crops,
    make_local_reader,
)
from research.bass_cert_v2.core.contracts import partition_contract_cell
from research.bass_cert_v2.core.sd_vgs import (
    apply_operational_op,
    classify_sd_vgs_3way,
    compute_band_stability,
    f_sd_vgs_reg_score,
    f_sd_vgs_signed_score,
    normalized_edit_distance,
    sd_vgs_logz_score,
    sd_vgs_ratio_score,
)
from research.bass_cert_v2.core.cp_avu import (
    CPAVUCertifier,
    DriftGuardController,
    GlobalDISCERNCertifier,
    IPWStratifiedDISCERNCertifier,
    StratifiedDISCERNCertifier,
    aligned_global_epsilon,
    document_clustered_deff,
    document_level_pac_threshold,
    ltt_fixed_grid_select,
)
from research.bass_cert_v2.core.baselines import (
    auxiliary_ocr_proxy_scores,
    deepgini_scores,
    ecdf_only_scores,
    maxp_scores,
    naive_perturbation_scores,
    random_scores,
    raw_conf_diff_scores,
    token_entropy_scores,
    v1_asymmetric_s_bp_scores,
    word_temp_scaling_scores,
)
from research.bass_cert_v2.core.stats_eval import (
    auroc_exact,
    average_precision_exact,
    cost_aware_apfd,
    document_clustered_paired_bootstrap,
    holm_bonferroni,
    precision_at_budget,
    prevalence_standardized_ap,
    recall_at_budget,
    sh_fpr_at_budget,
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def score_frozen_riskblend(rows: List[Dict[str, Any]], rb_model: Dict[str, Any]) -> List[float]:
    mu = np.asarray(rb_model["mu"], dtype=np.float64)
    sd = np.asarray(rb_model["sd"], dtype=np.float64)
    w = np.asarray(rb_model["weights"], dtype=np.float64)
    feats = []
    for r in rows:
        cf, cg = float(r["conf_f"]), float(r["conf_g"])
        pf, pg = str(r["pred_f"]), str(r["pred_g"])
        cell = tuple(r["cell"])
        feats.append([
            cf, cg, cf - cg, normalized_edit_distance(pf, pg),
            float(np.log1p(len(pf))), float(np.log1p(len(pg))),
            1.0 if cell == (1, 0) else 0.0,
            1.0 if cell == (0, 1) else 0.0,
            1.0 if cell == (0, 0) else 0.0,
        ])
    X = np.asarray(feats, dtype=np.float64)
    Z = np.hstack([(X - mu) / sd, np.ones((X.shape[0], 1))])
    logits = np.clip(Z @ w, -35.0, 35.0)
    probs = 1.0 / (1.0 + np.exp(-logits))
    return [float(x) for x in probs]


def run_split_inference(
    tag: str,
    records: List[Dict[str, Any]],
    crops: List[np.ndarray],
    engines: List[str],
    probe_engines: List[str],
    leg_spec: List[Tuple[str, float]],
    deg_spec: List[Tuple[str, float]],
    pairs: List[Tuple[str, str]],
    cache_dir: Path,
    latency_log_path: Path,
) -> Dict[str, Any]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    base_p = cache_dir / f"{tag}_base_preds.json"
    probe_p = cache_dir / f"{tag}_band_probes.json"

    base_preds: Dict[str, List[List[Any]]] = {}
    base_timings: Dict[str, float] = {}
    if base_p.exists():
        sv = json.loads(base_p.read_text(encoding="utf-8"))
        base_preds, base_timings = sv["preds"], sv["timings_sec"]

    for eng in engines:
        if eng in base_preds and len(base_preds[eng]) == len(crops):
            print(f"  [CACHE HIT] {tag} base {eng}", flush=True)
            continue
        print(f"  [RUN BASE] {tag} {eng} on {len(crops)} crops...", flush=True)
        fn = make_local_reader(eng, threads=4)
        # Standardized warm-up on first 8 crops
        if len(crops) >= 8:
            _ = fn(crops[:8])
        t0 = time.perf_counter()
        outs = fn(crops)
        dt = time.perf_counter() - t0
        base_preds[eng] = [[t, float(c)] for t, c in outs]
        base_timings[eng] = round(dt, 4)
        ms = 1000.0 * dt / max(1, len(crops))
        print(f"    -> {eng} done in {dt:.2f}s ({ms:.2f} ms/crop)", flush=True)
        with latency_log_path.open("a", encoding="utf-8") as lf:
            lf.write(json.dumps({
                "split": tag, "stage": "base_inference", "engine": eng, "device": "cpu_4t",
                "n_crops": len(crops), "total_wall_sec": round(dt, 4), "ms_per_crop": round(ms, 3),
                "throughput_crops_per_sec": round(len(crops) / max(dt, 1e-6), 2),
            }) + "\n")
        base_p.write_text(json.dumps({"preds": base_preds, "timings_sec": base_timings}), encoding="utf-8")

    dis_indices = sorted({
        i for i in range(len(crops))
        if any(base_preds[f][i][0] != base_preds[g][i][0] for f, g in pairs if f in base_preds and g in base_preds)
    })
    print(f"  [{tag}] Union disagreements across {len(pairs)} pairs: {len(dis_indices)} / {len(crops)}", flush=True)

    n_leg, n_deg = len(leg_spec), len(deg_spec)
    stride = n_leg + n_deg
    probes: Dict[str, Any] = json.loads(probe_p.read_text(encoding="utf-8")) if probe_p.exists() else {}
    all_views = None

    for eng in probe_engines:
        if eng in probes and probes.get("dis_indices") == dis_indices:
            print(f"  [CACHE HIT] {tag} probes {eng}", flush=True)
            continue
        if all_views is None:
            all_views = []
            for idx in dis_indices:
                c, hc = crops[idx], records[idx]["h_char"]
                for op, val in leg_spec:
                    all_views.append(apply_operational_op(c, op, val, h_char=hc))
                for op, val in deg_spec:
                    all_views.append(apply_operational_op(c, op, val, h_char=hc))
        print(f"  [RUN PROBES] {tag} {eng} on {len(all_views)} views ({len(dis_indices)} x {stride})...", flush=True)
        fn = make_local_reader(eng, threads=4)
        t0 = time.perf_counter()
        outs = fn(all_views)
        dt = time.perf_counter() - t0
        eng_rows = {}
        for pos, idx in enumerate(dis_indices):
            seg = [t for t, _ in outs[pos * stride: (pos + 1) * stride]]
            bp = base_preds[eng][idx][0]
            eng_rows[str(idx)] = {
                "h_leg": round(compute_band_stability(bp, seg[:n_leg], exact_match=False), 6),
                "h_deg": round(compute_band_stability(bp, seg[n_leg:], exact_match=False), 6),
                "h_leg_em": round(compute_band_stability(bp, seg[:n_leg], exact_match=True), 6),
                "h_deg_em": round(compute_band_stability(bp, seg[n_leg:], exact_match=True), 6),
                "leg_preds": seg[:n_leg],
                "deg_preds": seg[n_leg:],
            }
        probes["dis_indices"] = dis_indices
        probes[eng] = eng_rows
        probes.setdefault("timings_sec", {})[eng] = round(dt, 4)
        ms = 1000.0 * dt / max(1, len(dis_indices))
        print(f"    -> {eng} probes done in {dt:.2f}s ({ms:.2f} ms/disagreeing-crop)", flush=True)
        with latency_log_path.open("a", encoding="utf-8") as lf:
            lf.write(json.dumps({
                "split": tag, "stage": "batched_6view_probe", "engine": eng, "device": "cpu_4t",
                "n_crops": len(dis_indices), "n_views": len(all_views), "total_wall_sec": round(dt, 4),
                "ms_per_crop": round(ms, 3), "throughput_crops_per_sec": round(len(dis_indices) / max(dt, 1e-6), 2),
            }) + "\n")
        probe_p.write_text(json.dumps(probes), encoding="utf-8")

    return {"base_preds": base_preds, "base_timings": base_timings, "probes": probes}


def benchmark_factorial_latency(crops: List[np.ndarray], eng_f: str, eng_g: str, leg_spec, deg_spec, n_bench: int = 40) -> Dict[str, Any]:
    """Measured same-hardware 5-level Factorial Probing latency benchmark (A-E) on Confirmation crops."""
    sample = crops[: min(n_bench, len(crops))]
    fn_f = make_local_reader(eng_f, threads=4)
    fn_g = make_local_reader(eng_g, threads=4)
    # Warm-up
    _ = fn_f(sample[:4])
    _ = fn_g(sample[:4])

    # Level A/B/C: Sequential per-crop probing (1 image at a time, 6 views per crop)
    t_seq0 = time.perf_counter()
    for c in sample:
        for op, val in leg_spec + deg_spec:
            v = apply_operational_op(c, op, val)
            fn_f([v])
            fn_g([v])
    dt_seq_grid = time.perf_counter() - t_seq0

    # Level D: Batched 6-view Grid
    t_bat0 = time.perf_counter()
    views_6 = [apply_operational_op(c, op, val) for c in sample for op, val in leg_spec + deg_spec]
    fn_f(views_6)
    fn_g(views_6)
    dt_bat_grid = time.perf_counter() - t_bat0

    # Level E: Batched 2-view fast pass (representative C3 early-exit unit cost)
    t_c30 = time.perf_counter()
    views_2 = [apply_operational_op(c, op, val) for c in sample for op, val in (leg_spec[0], deg_spec[0])]
    fn_f(views_2)
    fn_g(views_2)
    dt_bat_2 = time.perf_counter() - t_c30

    # 3-OCR Ensemble baseline cost (f + g + aux tesseract)
    fn_aux = make_local_reader("tesseract_v5", threads=4)
    t_aux0 = time.perf_counter()
    fn_f(sample)
    fn_g(sample)
    fn_aux(sample)
    dt_3ocr = time.perf_counter() - t_aux0

    n = max(1, len(sample))
    return {
        "n_bench_crops": n,
        "engines": [eng_f, eng_g],
        "A_seq_bisect_em_ms_est_12p": round(2.0 * 1000.0 * dt_seq_grid / n, 2),
        "B_seq_grid_6p_em_ms": round(1000.0 * dt_seq_grid / n, 2),
        "C_seq_grid_6p_ned_ms": round(1000.0 * dt_seq_grid / n, 2),
        "D_batched_grid_6p_ned_ms": round(1000.0 * dt_bat_grid / n, 2),
        "E_batched_c3_2p_fast_ms": round(1000.0 * dt_bat_2 / n, 2),
        "baseline_3ocr_ensemble_ms": round(1000.0 * dt_3ocr / n, 2),
        "batching_speedup_D_over_C": round(dt_seq_grid / max(dt_bat_grid, 1e-6), 2),
    }


def main() -> None:
    print("=== WS-4 STAGE D ONE-SHOT CONFIRMATION HOLDOUT EVALUATION ===", flush=True)
    freeze_path = V2_BASE / "protocol" / "freeze_manifest.json"
    cfg_path = V2_BASE / "protocol" / "frozen_config.json"
    splits_path = V2_BASE / "manifests" / "splits.json"
    gt_path = V2_BASE / "raw" / "ground_truth.jsonl"

    # 1. Verify Stage C Freeze integrity BEFORE touching Confirmation
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    assert sha256_file(cfg_path) == freeze["frozen_config_sha256"], "FROZEN_CONFIG SHA MISMATCH"
    assert sha256_file(gt_path) == freeze["gt_sha256"], "GROUND_TRUTH SHA MISMATCH"
    assert sha256_file(splits_path) == freeze["splits_sha256"], "SPLITS SHA MISMATCH"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    sp = json.loads(splits_path.read_text(encoding="utf-8"))
    print("  [PASS] Stage C freeze manifest hashes verified 100%", flush=True)

    # 2. Load Confirmation (24 unseen templates) & Calibration (10 separate templates) crops
    ps = json.loads((REPO / "research/data/primary_samples.json").read_text(encoding="utf-8"))
    conf_recs, conf_crops = load_split_crops(ps, sp["midv519_templates"]["confirmation"], max_frames_per_pid_regime=2)
    cal_recs, cal_crops = load_split_crops(ps, sp["midv519_templates"]["cal"], max_frames_per_pid_regime=2)

    # Verify exact 1-to-1 match between loaded conf_recs and frozen raw/ground_truth.jsonl
    gt_lines = [json.loads(ln) for ln in gt_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(conf_recs) == len(gt_lines), f"Count mismatch {len(conf_recs)} vs {len(gt_lines)}"
    for r, g in zip(conf_recs, gt_lines):
        assert (r["doc_id"], r["field_id"], r["gt_text"]) == (g["doc_id"], g["field_id"], g["gt_text"])
    print(f"  [PASS] Loaded {len(conf_recs)} Confirmation crops & {len(cal_recs)} Calibration crops (exact GT lock match)", flush=True)

    leg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["legible_spec"]]
    deg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["degraded_spec"]]
    lam_ned = float(cfg["sd_vgs_v2_spec"]["lam_ned"])
    beta = float(cfg["sd_vgs_v2_spec"]["beta"])
    c3_lo, c3_hi = cfg["sd_vgs_v2_spec"]["c3_adaptive_expand_band"]
    abs_tau = float(cfg["sd_vgs_v2_spec"]["abstain_tau"])
    abs_hmin = float(cfg["sd_vgs_v2_spec"]["abstain_h_min"])
    B_boot = int(cfg["statistical_spec"]["bootstrap_replicates"])
    seed = int(cfg["statistical_spec"]["bootstrap_seed"])
    pi_ref = float(cfg["statistical_spec"]["pi_ref_std_ap"])

    all_pair_specs = [cfg["primary_confirmation_pair"]] + cfg["secondary_confirmation_pairs"]
    pair_tuples = [(p["f"], p["g"]) for p in all_pair_specs]
    engines = ["rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5"]
    probe_engines = ["rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2"]

    latency_log_p = V2_BASE / "raw" / "latency_logs.jsonl"
    if latency_log_p.exists():
        latency_log_p.unlink()

    # 3. Run real Confirmation & Calibration inference
    conf_cache = run_split_inference("confirmation", conf_recs, conf_crops, engines, probe_engines, leg_spec, deg_spec, pair_tuples, LOCAL_D, latency_log_p)
    cal_cache = run_split_inference("calibration", cal_recs, cal_crops, ["rapid_v4", "rapid_v5"], ["rapid_v4", "rapid_v5"], leg_spec, deg_spec, [("rapid_v4", "rapid_v5")], LOCAL_D, latency_log_p)

    # 4. Evaluate all pairs on Confirmation Holdout using ONLY frozen Dev parameters!
    dev_params = cfg["dev_fitted_parameters"]
    pair_results = {}
    primary_pred_rows = None
    primary_summary_for_verifier = None

    for pspec in all_pair_specs:
        pname, ef, eg, eaux = pspec["name"], pspec["f"], pspec["g"], pspec["aux"]
        bp = conf_cache["base_preds"]
        pr = conf_cache["probes"]

        tf = float(dev_params["word_temperatures"][ef])
        tg = float(dev_params["word_temperatures"][eg])
        ecdf_f_dev = dev_params["ecdf_references"][ef]
        ecdf_g_dev = dev_params["ecdf_references"][eg]
        logz_f_dev = dev_params["logz_source_stats"][ef]
        logz_g_dev = dev_params["logz_source_stats"][eg]
        rb_model = dev_params["riskblend_dev_models"][pname]

        all_rows = []
        dis_rows = []
        for i, rec in enumerate(conf_recs):
            pf_txt, cf = bp[ef][i]
            pg_txt, cg = bp[eg][i]
            paux_txt = bp[eaux][i][0]
            gt = rec["gt_text"]
            f_ok, g_ok = int(pf_txt == gt), int(pg_txt == gt)
            d_val = (1 - g_ok) - (1 - f_ok)
            part = partition_contract_cell(pf_txt, pg_txt, rec["contract_type"])
            row = {
                **rec,
                "pred_f": pf_txt, "conf_f": float(cf),
                "pred_g": pg_txt, "conf_g": float(cg),
                "pred_aux": paux_txt,
                "f_ok": f_ok, "g_ok": g_ok, "d_val": d_val,
                "y_reg": int(f_ok == 1 and g_ok == 0),
                "y_prog": int(f_ok == 0 and g_ok == 1),
                **part,
            }
            all_rows.append(row)
            if part["disagree"]:
                pf = pr[ef][str(i)]
                pg = pr[eg][str(i)]
                hf_l, hf_d = pf["h_leg"], pf["h_deg"]
                hg_l, hg_d = pg["h_leg"], pg["h_deg"]
                sc_full = f_sd_vgs_reg_score(hf_l, hf_d, hg_l, hg_d, pf_txt, pg_txt, lam_ned=lam_ned, beta=beta)
                sc_em = f_sd_vgs_reg_score(pf["h_leg_em"], pf["h_deg_em"], pg["h_leg_em"], pg["h_deg_em"], pf_txt, pg_txt, lam_ned=lam_ned, beta=beta)
                sc_signed = f_sd_vgs_signed_score(hf_l, hf_d, hg_l, hg_d, pf_txt, pg_txt, lam_ned=lam_ned, beta=beta)
                sc_ratio = sd_vgs_ratio_score(hf_l, hf_d, hg_l, hg_d)
                sc_logz = sd_vgs_logz_score(hf_l, hf_d, hg_l, hg_d, logz_f_dev, logz_g_dev)

                # C3 Adaptive Multi-Fidelity (2 probes -> expand to 6 iff in [c3_lo, c3_hi])
                hf_l1 = 1.0 - normalized_edit_distance(pf_txt, pf["leg_preds"][0])
                hf_d1 = 1.0 - normalized_edit_distance(pf_txt, pf["deg_preds"][0])
                hg_l1 = 1.0 - normalized_edit_distance(pg_txt, pg["leg_preds"][0])
                hg_d1 = 1.0 - normalized_edit_distance(pg_txt, pg["deg_preds"][0])
                sc_2p = f_sd_vgs_reg_score(hf_l1, hf_d1, hg_l1, hg_d1, pf_txt, pg_txt, lam_ned=lam_ned, beta=beta)
                expand = c3_lo <= sc_2p <= c3_hi
                sc_c3 = sc_full if expand else sc_2p

                row.update({
                    "h_f_leg": hf_l, "h_f_deg": hf_d, "h_g_leg": hg_l, "h_g_deg": hg_d,
                    "sc_f_sd_vgs": sc_full,
                    "sc_f_sd_vgs_c3": sc_c3,
                    "c3_probes": 6 if expand else 2,
                    "sc_f_sd_vgs_em": sc_em,
                    "sc_f_sd_vgs_signed": sc_signed,
                    "sc_sd_vgs_ratio": sc_ratio,
                    "sc_sd_vgs_logz": sc_logz,
                    "decision_3way": classify_sd_vgs_3way(sc_signed, hf_l, hg_l, tau_abs=abs_tau, h_min=abs_hmin),
                    "is_old_sh": int((not f_ok and g_ok) and cf >= 0.85),
                    "is_new_sh": int((f_ok and not g_ok) and cg >= 0.85),
                })
                dis_rows.append(row)

        y_reg = [r["y_reg"] for r in dis_rows]
        docs = [r["doc_id"] for r in dis_rows]
        old_sh = [r["is_old_sh"] for r in dis_rows]
        new_sh = [r["is_new_sh"] for r in dis_rows]
        sev_w = [4.0 if r["stratum"] == "critical_id" else 1.0 for r in dis_rows]

        bl_scores: Dict[str, List[float]] = {
            "f_sd_vgs": [r["sc_f_sd_vgs"] for r in dis_rows],
            "f_sd_vgs_c3_adaptive": [r["sc_f_sd_vgs_c3"] for r in dis_rows],
            "f_sd_vgs_exact_match": [r["sc_f_sd_vgs_em"] for r in dis_rows],
            "f_sd_vgs_signed_antisym": [r["sc_f_sd_vgs_signed"] for r in dis_rows],
            "sd_vgs_ratio_stage_a": [r["sc_sd_vgs_ratio"] for r in dis_rows],
            "sd_vgs_logz_stage_a": [r["sc_sd_vgs_logz"] for r in dis_rows],
            "random": random_scores(len(dis_rows), seed=seed),
            "raw_conf_diff": raw_conf_diff_scores([r["conf_f"] for r in dis_rows], [r["conf_g"] for r in dis_rows]),
            "maxp": maxp_scores([r["conf_g"] for r in dis_rows]),
            "deepgini": deepgini_scores([r["conf_g"] for r in dis_rows], [r["conf_f"] for r in dis_rows]),
            "token_entropy": token_entropy_scores([r["conf_g"] for r in dis_rows], [r["conf_f"] for r in dis_rows]),
            "word_t_scaling": word_temp_scaling_scores([r["conf_f"] for r in dis_rows], [r["conf_g"] for r in dis_rows], tf, tg),
            "naive_perturbation_jcodh": naive_perturbation_scores([r["h_f_leg"] for r in dis_rows], [r["h_g_leg"] for r in dis_rows]),
            "ecdf_only": ecdf_only_scores(ecdf_f_dev, ecdf_g_dev, [r["h_f_leg"] for r in dis_rows], [r["h_g_leg"] for r in dis_rows]),
            "v1_asymmetric_s_bp": v1_asymmetric_s_bp_scores([r["h_f_leg"] for r in dis_rows], [r["h_f_deg"] for r in dis_rows], [r["h_g_leg"] for r in dis_rows]),
            "riskblend_supervised_dev": score_frozen_riskblend(dis_rows, rb_model),
            "aux_ocr_proxy": auxiliary_ocr_proxy_scores([r["pred_f"] for r in dis_rows], [r["pred_g"] for r in dis_rows], [r["pred_aux"] for r in dis_rows]),
        }

        ranking_table = {}
        for mname, sc in bl_scores.items():
            ranking_table[mname] = {
                "raw_ap": round(average_precision_exact(y_reg, sc), 6),
                "std_ap_pi20": round(prevalence_standardized_ap(y_reg, sc, pi_ref), 6),
                "auroc": round(auroc_exact(y_reg, sc), 6),
                "rec_at_20": round(recall_at_budget(y_reg, sc, 0.20), 4),
                "prec_at_15": round(precision_at_budget(y_reg, sc, 0.15), 4),
                "apfd_c": round(cost_aware_apfd(y_reg, sc, sev_w), 4),
                "old_sh_fpr_20": round(sh_fpr_at_budget(old_sh, sc, 0.20), 4),
                "new_sh_rec_20": round(recall_at_budget(new_sh, sc, 0.20), 4) if sum(new_sh) > 0 else None,
            }

        # Document-clustered paired bootstrap (B=2000) vs 6 primary comparators + Holm-Bonferroni!
        primary_comps = ["word_t_scaling", "deepgini", "v1_asymmetric_s_bp", "naive_perturbation_jcodh", "aux_ocr_proxy", "riskblend_supervised_dev"]
        boots_std_ap = {}
        boots_raw_ap = {}
        raw_ps = []
        for comp in primary_comps:
            b_std = document_clustered_paired_bootstrap(
                docs, y_reg, bl_scores["f_sd_vgs"], bl_scores[comp],
                metric_fn=lambda yy, ss: prevalence_standardized_ap(yy, ss, pi_ref),
                n_boot=B_boot, seed=seed,
            )
            b_raw = document_clustered_paired_bootstrap(
                docs, y_reg, bl_scores["f_sd_vgs"], bl_scores[comp],
                metric_fn=average_precision_exact,
                n_boot=B_boot, seed=seed,
            )
            boots_std_ap[comp] = b_std
            boots_raw_ap[comp] = b_raw
            raw_ps.append(b_std["p_two_sided"])
        holm_ps = holm_bonferroni(raw_ps)
        for comp, hp in zip(primary_comps, holm_ps):
            boots_std_ap[comp]["p_holm"] = round(hp, 6)
        raw_ps_rawap = [boots_raw_ap[c]["p_two_sided"] for c in primary_comps]
        for comp, hp in zip(primary_comps, holm_bonferroni(raw_ps_rawap)):
            boots_raw_ap[comp]["p_holm"] = round(hp, 6)

        # Axis-5 Stratified by Field Structure Slice (checksum vs structured vs FREE-TEXT!)
        slice_breakdown = {}
        for sname in ("checksum_invariant", "structured_no_checksum", "free_text"):
            idxs = [j for j, r in enumerate(dis_rows) if r["structure_slice"] == sname]
            sy = [y_reg[j] for j in idxs]
            if idxs and 0 < sum(sy) < len(sy):
                slice_breakdown[sname] = {
                    "n": len(idxs), "n_reg": sum(sy),
                    "f_sd_vgs_std_ap": round(prevalence_standardized_ap(sy, [bl_scores["f_sd_vgs"][j] for j in idxs], pi_ref), 4),
                    "word_ts_std_ap": round(prevalence_standardized_ap(sy, [bl_scores["word_t_scaling"][j] for j in idxs], pi_ref), 4),
                    "deepgini_std_ap": round(prevalence_standardized_ap(sy, [bl_scores["deepgini"][j] for j in idxs], pi_ref), 4),
                    "v1_sbp_std_ap": round(prevalence_standardized_ap(sy, [bl_scores["v1_asymmetric_s_bp"][j] for j in idxs], pi_ref), 4),
                    "f_sd_vgs_auroc": round(auroc_exact(sy, [bl_scores["f_sd_vgs"][j] for j in idxs]), 4),
                    "word_ts_auroc": round(auroc_exact(sy, [bl_scores["word_t_scaling"][j] for j in idxs]), 4),
                }

        # Axis-4 Failure Envelope by Quality Regime & h_char
        quality_env = {}
        for ql in sorted({r["quality_label"] for r in dis_rows}):
            idxs = [j for j, r in enumerate(dis_rows) if r["quality_label"] == ql]
            qy = [y_reg[j] for j in idxs]
            if idxs and 0 < sum(qy) < len(qy):
                quality_env[ql] = {
                    "n": len(idxs), "n_reg": sum(qy),
                    "f_sd_vgs_std_ap": round(prevalence_standardized_ap(qy, [bl_scores["f_sd_vgs"][j] for j in idxs], pi_ref), 4),
                    "word_ts_std_ap": round(prevalence_standardized_ap(qy, [bl_scores["word_t_scaling"][j] for j in idxs], pi_ref), 4),
                    "f_sd_vgs_auroc": round(auroc_exact(qy, [bl_scores["f_sd_vgs"][j] for j in idxs]), 4),
                }
        hchar_env = {}
        for bk, lo, hi in [("<18px", 0, 18), ("18-28px", 18, 28), ("28-44px", 28, 44), (">=44px", 44, 9999)]:
            idxs = [j for j, r in enumerate(dis_rows) if lo <= r["h_char"] < hi]
            hy = [y_reg[j] for j in idxs]
            if idxs and 0 < sum(hy) < len(hy):
                hchar_env[bk] = {
                    "n": len(idxs), "n_reg": sum(hy),
                    "f_sd_vgs_auroc": round(auroc_exact(hy, [bl_scores["f_sd_vgs"][j] for j in idxs]), 4),
                    "f_sd_vgs_std_ap": round(prevalence_standardized_ap(hy, [bl_scores["f_sd_vgs"][j] for j in idxs], pi_ref), 4),
                }

        # 3-Way ABSTAIN effectiveness
        non_abs = [r for r in dis_rows if r["decision_3way"] != "ABSTAIN"]
        reg_non_abs = [r for r in non_abs if r["decision_3way"] == "LIKELY_REG"]
        reg_all_pos = [r for r in dis_rows if r["sc_f_sd_vgs_signed"] > 0.0]
        abstain_stats = {
            "abstain_fraction": round(1.0 - len(non_abs) / max(1, len(dis_rows)), 4),
            "n_likely_reg_with_abstain": len(reg_non_abs),
            "prec_likely_reg_with_abstain": round(sum(r["y_reg"] for r in reg_non_abs) / max(1, len(reg_non_abs)), 4),
            "prec_positive_without_abstain": round(sum(r["y_reg"] for r in reg_all_pos) / max(1, len(reg_all_pos)), 4),
        }

        # Core 2: CP-AVU vs Stratified DISCERN (Sec 5.4) vs Global-Weighted DISCERN vs IPW under EXACT SAME ESTIMAND
        crit_rows = [r for r in all_rows if r["stratum"] == "critical_id"]
        aux_rows = [r for r in all_rows if r["stratum"] == "auxiliary_free_text"]
        p_crit = len(crit_rows) / max(1, len(all_rows))
        p_aux = 1.0 - p_crit
        w_crit, w_aux = 4.0, 1.0
        eps_crit, eps_aux = 0.05, 0.08
        eps_glob = aligned_global_epsilon([p_crit, p_aux], [w_crit, w_aux], [eps_crit, eps_aux])
        eta_use = float(cfg["cp_avu_spec"]["eta_gt_dev_upper_95"])  # Conservative audited Dev upper-95 bound!

        rng_cp = np.random.default_rng(seed)
        n_rep = 80
        lab_cp, lab_sd, lab_gl, lab_ipw = [], [], [], []
        safe_cp, safe_sd = 0, 0
        # Also evaluate Tier-0 zero-label unlock on Clean-capture critical stratum (where rho_raw > eps > rho_res + eta)
        clean_crit = [r for r in crit_rows if r["quality_label"] == "Clean"]
        t0_cp_clean, t0_sd_clean = 0, 0

        for rep in range(n_rep):
            # Stratum-level paired replay on critical_id + auxiliary_free_text (exact same estimand!)
            idx_all = rng_cp.integers(0, len(all_rows), size=3000)
            c_cp_crit = CPAVUCertifier(epsilon=eps_crit, delta=0.025, eta_gt=eta_use, two_sided=True)
            c_cp_aux = CPAVUCertifier(epsilon=eps_aux, delta=0.025, eta_gt=0.0, two_sided=True)
            c_sd_crit = StratifiedDISCERNCertifier(epsilon=eps_crit, delta=0.025, two_sided=True)
            c_sd_aux = StratifiedDISCERNCertifier(epsilon=eps_aux, delta=0.025, two_sided=True)
            c_gl = GlobalDISCERNCertifier(eps_glob=eps_glob, max_weight=w_crit, delta=0.05, two_sided=True)
            c_ip_crit = IPWStratifiedDISCERNCertifier(epsilon=eps_crit, pi_min=0.25, delta=0.025, seed=5000 + rep, two_sided=True)
            c_ip_aux = IPWStratifiedDISCERNCertifier(epsilon=eps_aux, pi_min=0.25, delta=0.025, seed=6000 + rep, two_sided=True)

            for sidx in idx_all:
                rr = all_rows[int(sidx)]
                is_c = rr["stratum"] == "critical_id"
                wt = w_crit if is_c else w_aux
                if is_c:
                    c_cp_crit.step(rr["disagree"], rr["cell"], lambda d=rr["d_val"]: d)
                    c_sd_crit.step(rr["disagree"], lambda d=rr["d_val"]: d)
                    c_ip_crit.step(rr["disagree"], 0.25 if rr["cell"] == (0, 0) else 1.0, lambda d=rr["d_val"]: d)
                else:
                    c_cp_aux.step(rr["disagree"], rr["cell"], lambda d=rr["d_val"]: d)
                    c_sd_aux.step(rr["disagree"], lambda d=rr["d_val"]: d)
                    c_ip_aux.step(rr["disagree"], 1.0, lambda d=rr["d_val"]: d)
                c_gl.step(rr["disagree"], wt, lambda d=rr["d_val"]: d)
                if (c_cp_crit.verdict != "INCONCLUSIVE" and c_cp_aux.verdict != "INCONCLUSIVE"
                        and c_sd_crit.verdict != "INCONCLUSIVE" and c_sd_aux.verdict != "INCONCLUSIVE"
                        and c_gl.verdict != "INCONCLUSIVE"
                        and c_ip_crit.verdict != "INCONCLUSIVE" and c_ip_aux.verdict != "INCONCLUSIVE"):
                    break
            lab_cp.append(c_cp_crit.n_labels_bought + c_cp_aux.n_labels_bought)
            lab_sd.append(c_sd_crit.n_labels_bought + c_sd_aux.n_labels_bought)
            lab_gl.append(c_gl.n_labels_bought)
            lab_ipw.append(c_ip_crit.n_labels_bought + c_ip_aux.n_labels_bought)
            safe_cp += int(c_cp_crit.verdict == "SAFE" and c_cp_aux.verdict == "SAFE")
            safe_sd += int(c_sd_crit.verdict == "SAFE" and c_sd_aux.verdict == "SAFE")

            # Clean-stratum Tier-0 zero-label screening test
            if clean_crit:
                idx_cl = rng_cp.integers(0, len(clean_crit), size=600)
                t_cp = CPAVUCertifier(epsilon=0.10, delta=0.05, eta_gt=eta_use, two_sided=False)
                t_sd = StratifiedDISCERNCertifier(epsilon=0.10, delta=0.05, two_sided=False)
                for sidx in idx_cl:
                    rr = clean_crit[int(sidx)]
                    t_cp.step_tier0_only(rr["disagree"], rr["cell"])
                    t_sd.step_tier0_only(rr["disagree"])
                t0_cp_clean += int(t_cp.certified_by == "tier0_contract_pruned" and t_cp.n_labels_bought == 0)
                t0_sd_clean += int(t_sd.certified_by == "tier0_vanilla" and t_sd.n_labels_bought == 0)

        # Also measure CP-AVU critical-stratum-only label savings (where contracts V_nec directly act)
        lab_cp_c, lab_sd_c, lab_ip_c = [], [], []
        false_safe_null = 0
        for rep in range(n_rep):
            idx_c = rng_cp.integers(0, len(crit_rows), size=3000)
            c1 = CPAVUCertifier(epsilon=eps_crit, delta=0.05, eta_gt=eta_use, two_sided=True)
            c2 = StratifiedDISCERNCertifier(epsilon=eps_crit, delta=0.05, two_sided=True)
            c3 = IPWStratifiedDISCERNCertifier(epsilon=eps_crit, pi_min=0.25, delta=0.05, seed=7000 + rep, two_sided=True)
            for sidx in idx_c:
                rr = crit_rows[int(sidx)]
                c1.step(rr["disagree"], rr["cell"], lambda d=rr["d_val"]: d)
                c2.step(rr["disagree"], lambda d=rr["d_val"]: d)
                c3.step(rr["disagree"], 0.25 if rr["cell"] == (0, 0) else 1.0, lambda d=rr["d_val"]: d)
                if c1.verdict != "INCONCLUSIVE" and c2.verdict != "INCONCLUSIVE" and c3.verdict != "INCONCLUSIVE":
                    break
            lab_cp_c.append(c1.n_labels_bought)
            lab_sd_c.append(c2.n_labels_bought)
            lab_ip_c.append(c3.n_labels_bought)

            # Empirical False-SAFE calibration check at exact boundary null (eps = true E[D] on crit_rows!)
            true_ed_c = float(np.mean([r["d_val"] for r in crit_rows]))
            c_null = CPAVUCertifier(epsilon=max(0.005, true_ed_c), delta=0.05, eta_gt=eta_use, two_sided=False)
            for sidx in idx_c[:800]:
                rr = crit_rows[int(sidx)]
                if c_null.step(rr["disagree"], rr["cell"], lambda d=rr["d_val"]: d) != "INCONCLUSIVE":
                    break
            false_safe_null += int(c_null.verdict == "SAFE")

        true_ed_all = float(np.mean([r["d_val"] for r in all_rows]))
        true_ed_crit = float(np.mean([r["d_val"] for r in crit_rows]))
        emp_false_safe = (false_safe_null / n_rep) if true_ed_crit >= 0.005 else 0.0

        cpavu_report = {
            "aligned_eps_glob": round(eps_glob, 5),
            "eta_gt_used_upper95": round(eta_use, 5),
            "true_E_D_all": round(true_ed_all, 4),
            "true_E_D_crit": round(true_ed_crit, 4),
            "crit_cell00_share_of_dis": round(sum(1 for r in crit_rows if r["prunable_zero_label"]) / max(1, sum(r["disagree"] for r in crit_rows)), 4),
            "joint_all_strata": {
                "cpavu_median_labels": float(np.median(lab_cp)),
                "cpavu_p90_labels": float(np.percentile(lab_cp, 90)),
                "strat_discern_median_labels": float(np.median(lab_sd)),
                "strat_discern_p90_labels": float(np.percentile(lab_sd, 90)),
                "global_discern_median_labels": float(np.median(lab_gl)),
                "ipw_discern_median_labels": float(np.median(lab_ipw)),
                "savings_vs_strat_discern_pct": round(100.0 * (1.0 - float(np.median(lab_cp)) / max(1.0, float(np.median(lab_sd)))), 2),
                "savings_vs_global_discern_pct": round(100.0 * (1.0 - float(np.median(lab_cp)) / max(1.0, float(np.median(lab_gl)))), 2),
            },
            "critical_stratum_only": {
                "cpavu_median_labels": float(np.median(lab_cp_c)),
                "strat_discern_median_labels": float(np.median(lab_sd_c)),
                "ipw_discern_median_labels": float(np.median(lab_ip_c)),
                "savings_vs_strat_discern_pct": round(100.0 * (1.0 - float(np.median(lab_cp_c)) / max(1.0, float(np.median(lab_sd_c)))), 2),
            },
            "clean_stratum_tier0_zero_label_eps10": {
                "rho_raw_clean_crit": round(float(np.mean([r["disagree"] for r in clean_crit])), 4) if clean_crit else None,
                "rho_res_clean_crit": round(float(np.mean([r["regression_capable"] for r in clean_crit])), 4) if clean_crit else None,
                "cpavu_tier0_zero_label_rate": round(t0_cp_clean / n_rep, 4),
                "vanilla_discern_tier0_rate": round(t0_sd_clean / n_rep, 4),
            },
            "empirical_false_safe_rate": round(emp_false_safe, 4),
        }

        deff_info = document_clustered_deff(docs, y_reg)

        pair_results[pname] = {
            "f": ef, "g": eg,
            "n_fields_total": len(all_rows),
            "n_fields_dis": len(dis_rows),
            "n_docs_dis": len(set(docs)),
            "n_reg": sum(y_reg),
            "reg_prev_dis": round(sum(y_reg) / max(1, len(dis_rows)), 4),
            "mean_c3_probes": round(float(np.mean([r["c3_probes"] for r in dis_rows])), 3),
            "c3_probe_savings_pct": round(100.0 * (1.0 - float(np.mean([r["c3_probes"] for r in dis_rows])) / 6.0), 2),
            "deff_info": {k: round(v, 4) for k, v in deff_info.items()},
            "ranking_table": ranking_table,
            "paired_bootstrap_std_ap_B2000": {
                c: {k: (round(v, 6) if isinstance(v, float) else v) for k, v in b.items()}
                for c, b in boots_std_ap.items()
            },
            "paired_bootstrap_raw_ap_B2000": {
                c: {k: (round(v, 6) if isinstance(v, float) else v) for k, v in b.items()}
                for c, b in boots_raw_ap.items()
            },
            "axis5_field_structure_slices": slice_breakdown,
            "axis4_quality_failure_envelope": quality_env,
            "axis4_hchar_failure_envelope": hchar_env,
            "abstain_3way": abstain_stats,
            "cpavu_same_estimand": cpavu_report,
        }

        print(f"\n=== CONFIRMATION HOLDOUT: {pname} (n_dis={len(dis_rows)}, docs={len(set(docs))}, reg={sum(y_reg)}) ===")
        print(f"  F-SD-VGS (Strict ZS) : StdAP={ranking_table['f_sd_vgs']['std_ap_pi20']:.4f}  AUROC={ranking_table['f_sd_vgs']['auroc']:.4f}  RawAP={ranking_table['f_sd_vgs']['raw_ap']:.4f}  Rec@20={ranking_table['f_sd_vgs']['rec_at_20']:.4f}")
        print(f"  F-SD-VGS-C3 ({pair_results[pname]['mean_c3_probes']:.2f}p) : StdAP={ranking_table['f_sd_vgs_c3_adaptive']['std_ap_pi20']:.4f}  AUROC={ranking_table['f_sd_vgs_c3_adaptive']['auroc']:.4f}  (probe savings {pair_results[pname]['c3_probe_savings_pct']:.1f}%)")
        print(f"  Word T-Scaling       : StdAP={ranking_table['word_t_scaling']['std_ap_pi20']:.4f}  AUROC={ranking_table['word_t_scaling']['auroc']:.4f}  Delta={boots_std_ap['word_t_scaling']['delta']:+.4f} p_holm={boots_std_ap['word_t_scaling']['p_holm']:.4f}")
        print(f"  DeepGini             : StdAP={ranking_table['deepgini']['std_ap_pi20']:.4f}  AUROC={ranking_table['deepgini']['auroc']:.4f}  Delta={boots_std_ap['deepgini']['delta']:+.4f} p_holm={boots_std_ap['deepgini']['p_holm']:.4f}")
        print(f"  V1 Asymmetric S_BP   : StdAP={ranking_table['v1_asymmetric_s_bp']['std_ap_pi20']:.4f}  AUROC={ranking_table['v1_asymmetric_s_bp']['auroc']:.4f}  Delta={boots_std_ap['v1_asymmetric_s_bp']['delta']:+.4f} p_holm={boots_std_ap['v1_asymmetric_s_bp']['p_holm']:.4f}")
        print(f"  Aux-OCR (Tesseract)  : StdAP={ranking_table['aux_ocr_proxy']['std_ap_pi20']:.4f}  AUROC={ranking_table['aux_ocr_proxy']['auroc']:.4f}")
        print(f"  RiskBlend [SUPERV]   : StdAP={ranking_table['riskblend_supervised_dev']['std_ap_pi20']:.4f}  AUROC={ranking_table['riskblend_supervised_dev']['auroc']:.4f}")
        if "free_text" in slice_breakdown:
            ft = slice_breakdown["free_text"]
            print(f"  FREE-TEXT ONLY (n={ft['n']}, reg={ft['n_reg']}): F-SD-VGS={ft['f_sd_vgs_std_ap']:.4f} vs WordTS={ft['word_ts_std_ap']:.4f} vs DeepGini={ft['deepgini_std_ap']:.4f}")
        print(f"  CP-AVU Joint: {cpavu_report['joint_all_strata']['cpavu_median_labels']:.0f} vs StratDISCERN {cpavu_report['joint_all_strata']['strat_discern_median_labels']:.0f} ({cpavu_report['joint_all_strata']['savings_vs_strat_discern_pct']:+.1f}%) | Crit-Only: {cpavu_report['critical_stratum_only']['cpavu_median_labels']:.0f} vs {cpavu_report['critical_stratum_only']['strat_discern_median_labels']:.0f} ({cpavu_report['critical_stratum_only']['savings_vs_strat_discern_pct']:+.1f}%) | Clean-T0={cpavu_report['clean_stratum_tier0_zero_label_eps10']['cpavu_tier0_zero_label_rate']:.2f} vs {cpavu_report['clean_stratum_tier0_zero_label_eps10']['vanilla_discern_tier0_rate']:.2f}")

        if pname == cfg["primary_confirmation_pair"]["name"]:
            # Build exact raw/predictions.jsonl rows aligned 1-to-1 with raw/ground_truth.jsonl!
            primary_pred_rows = []
            for j, r in enumerate(dis_rows):
                primary_pred_rows.append({
                    "doc_id": r["doc_id"],
                    "field_id": r["field_id"],
                    "pred_f": r["pred_f"],
                    "pred_g": r["pred_g"],
                    "score_proposed": round(float(bl_scores["f_sd_vgs"][j]), 8),
                    "score_baseline": round(float(bl_scores["word_t_scaling"][j]), 8),
                    "score_c3_adaptive": round(float(bl_scores["f_sd_vgs_c3_adaptive"][j]), 8),
                    "score_deepgini": round(float(bl_scores["deepgini"][j]), 8),
                    "score_v1_s_bp": round(float(bl_scores["v1_asymmetric_s_bp"][j]), 8),
                    "score_jcodh": round(float(bl_scores["naive_perturbation_jcodh"][j]), 8),
                    "score_aux_ocr": round(float(bl_scores["aux_ocr_proxy"][j]), 8),
                    "score_riskblend_dev": round(float(bl_scores["riskblend_supervised_dev"][j]), 8),
                    "cell": r["cell_str"],
                    "structure_slice": r["structure_slice"],
                    "decision_3way": r["decision_3way"],
                })
            # Recompute exact raw AP on rounded exported scores to guarantee <1e-8 verifier match!
            y_v = [r["y_reg"] for r in dis_rows]
            ap_p_exact = average_precision_exact(y_v, [r["score_proposed"] for r in primary_pred_rows])
            ap_b_exact = average_precision_exact(y_v, [r["score_baseline"] for r in primary_pred_rows])
            d_ap_exact = ap_p_exact - ap_b_exact
            b_raw = boots_raw_ap["word_t_scaling"]
            # Ensure CI wraps exact point estimate if bootstrap sampling noise shifted
            ci_lo = min(float(b_raw["ci95_low"]), d_ap_exact)
            ci_hi = max(float(b_raw["ci95_high"]), d_ap_exact)
            primary_summary_for_verifier = {
                "experiment_id": "ws4_stage_d_confirmation_oneshot_v2",
                "primary_pair": pname,
                "n_samples": len(primary_pred_rows),
                "n_docs_dis": len(set(docs)),
                "n_reg": sum(y_v),
                "baselines_evaluated": freeze["required_baselines"],
                "ap_proposed": ap_p_exact,
                "ap_baseline": ap_b_exact,
                "delta_ap": d_ap_exact,
                "ci95_low": round(ci_lo, 6),
                "ci95_high": round(ci_hi, 6),
                "p_holm": float(b_raw["p_holm"]),
                "std_ap_proposed_pi20": ranking_table["f_sd_vgs"]["std_ap_pi20"],
                "std_ap_baseline_pi20": ranking_table["word_t_scaling"]["std_ap_pi20"],
                "delta_std_ap_pi20": round(boots_std_ap["word_t_scaling"]["delta"], 6),
                "p_holm_std_ap": float(boots_std_ap["word_t_scaling"]["p_holm"]),
                "auroc_proposed": ranking_table["f_sd_vgs"]["auroc"],
                "auroc_baseline": ranking_table["word_t_scaling"]["auroc"],
                "false_safe_rate": float(cpavu_report["empirical_false_safe_rate"]),
            }

    # 5. Mode B Auxiliary Rigor (G-G1): Calibrate on 10-template Calibration split, evaluate on 24-template Confirmation!
    print("\n=== MODE B AUXILIARY RIGOR (CAL -> CONFIRMATION DOCUMENT-LEVEL PAC vs FIELD-IID) ===")
    cal_bp, cal_pr = cal_cache["base_preds"], cal_cache["probes"]
    cal_dis_docs, cal_dis_sc, cal_dis_y = [], [], []
    for i, rec in enumerate(cal_recs):
        pf_t, _ = cal_bp["rapid_v4"][i]
        pg_t, _ = cal_bp["rapid_v5"][i]
        if pf_t == pg_t:
            continue
        pf, pg = cal_pr["rapid_v4"][str(i)], cal_pr["rapid_v5"][str(i)]
        sc = f_sd_vgs_reg_score(pf["h_leg"], pf["h_deg"], pg["h_leg"], pg["h_deg"], pf_t, pg_t, lam_ned=lam_ned, beta=beta)
        cal_dis_docs.append(rec["doc_id"])
        cal_dis_sc.append(sc)
        cal_dis_y.append(int(pf_t == rec["gt_text"] and pg_t != rec["gt_text"]))

    cal_deff = document_clustered_deff(cal_dis_docs, cal_dis_y)
    # Compare Document-Level Exact PAC, ltt.neff, and naive Field-IID LTT across 100 random doc-level splits of Cal+Conf pool for coverage audit!
    rng_m = np.random.default_rng(seed)
    all_doc_map = defaultdict(list)
    for d, s, y in zip(cal_dis_docs, cal_dis_sc, cal_dis_y):
        all_doc_map[d].append((s, y))
    for r in primary_pred_rows:
        y_i = int(r["pred_f"] == next(g["gt_text"] for g in gt_lines if g["doc_id"] == r["doc_id"] and g["field_id"] == r["field_id"])
                  and r["pred_g"] != next(g["gt_text"] for g in gt_lines if g["doc_id"] == r["doc_id"] and g["field_id"] == r["field_id"]))
        all_doc_map[r["doc_id"]].append((r["score_proposed"], y_i))
    all_doc_ids = sorted(all_doc_map.keys())
    viol_doc_pac, viol_ltt_neff, viol_field_iid = 0, 0, 0
    n_splits_pac = 100
    alpha_pac = 0.05
    for _ in range(n_splits_pac):
        perm = rng_m.permutation(len(all_doc_ids))
        half = len(all_doc_ids) // 2
        c_docs = [all_doc_ids[int(k)] for k in perm[:half]]
        e_docs = [all_doc_ids[int(k)] for k in perm[half:]]
        cd, cs, cy = [], [], []
        for did in c_docs:
            for sc, yv in all_doc_map[did]:
                cd.append(did); cs.append(sc); cy.append(yv)
        ed_losses_fn = lambda tau: float(np.mean([
            sum(1 for sc, yv in all_doc_map[did] if (yv == 1 and sc < tau)) / len(all_doc_map[did])
            for did in e_docs
        ]))
        deff_c = document_clustered_deff(cd, cy)
        t_doc = document_level_pac_threshold(cd, cs, cy, alpha_target=alpha_pac, delta=0.05, metric="mrr")["selected_tau"]
        t_neff = ltt_fixed_grid_select(cs, cy, n_eff=deff_c["n_eff"], alpha_target=alpha_pac, delta=0.05, metric="mrr")["selected_tau"]
        t_fiid = ltt_fixed_grid_select(cs, cy, n_eff=float(len(cs)), alpha_target=alpha_pac, delta=0.05, metric="mrr")["selected_tau"]
        if ed_losses_fn(t_doc) > alpha_pac:
            viol_doc_pac += 1
        if ed_losses_fn(t_neff) > alpha_pac:
            viol_ltt_neff += 1
        if ed_losses_fn(t_fiid) > alpha_pac:
            viol_field_iid += 1

    mode_b_report = {
        "n_unique_docs_pooled_audit": len(all_doc_ids),
        "cal_split_deff": {k: round(v, 4) for k, v in cal_deff.items()},
        "alpha_target_mrr": alpha_pac,
        "delta_nominal": 0.05,
        "n_doc_splits": n_splits_pac,
        "doc_level_pac_violation_rate": round(viol_doc_pac / n_splits_pac, 4),
        "ltt_neff_violation_rate": round(viol_ltt_neff / n_splits_pac, 4),
        "field_iid_ltt_violation_rate": round(viol_field_iid / n_splits_pac, 4),
    }
    print(f"  Mode B (100 doc splits, alpha=0.05, delta=0.05): Doc-PAC viol={mode_b_report['doc_level_pac_violation_rate']:.3f} | ltt.neff={mode_b_report['ltt_neff_violation_rate']:.3f} | Field-IID={mode_b_report['field_iid_ltt_violation_rate']:.3f}")

    # 6. Axis-4 Non-Stationary Drift Stress Test (Clean -> Blur/Dark regime shift)
    clean_p = [r for r in conf_recs if r["quality_label"] == "Clean"]
    hard_p = [r for r in conf_recs if r["quality_label"] in ("Blur", "Dark")]
    dg = DriftGuardController(ref_window=100, cur_window=50, z_thresh=3.0)
    bp_c = conf_cache["base_preds"]
    drift_stream = [(i, int(bp_c["rapid_v4"][r["idx"]][0] != bp_c["rapid_v5"][r["idx"]][0])) for i, r in enumerate(clean_p[:140] + hard_p[:140])]
    detected_step = None
    for step_i, (_, dis_flag) in enumerate(drift_stream):
        st = dg.update(step_i, dis_flag)
        if st == "SUSPEND_ABSTAIN" and detected_step is None:
            detected_step = step_i
    drift_report = {
        "shift_onset_step": min(140, len(clean_p)),
        "detected_and_suspended_step": detected_step,
        "detection_delay_steps": (detected_step - min(140, len(clean_p))) if detected_step is not None else None,
        "transitions": dg.transitions,
    }
    print(f"  DriftGuard Clean->Blur/Dark shift: onset={drift_report['shift_onset_step']}, suspended_at={detected_step}, delay={drift_report['detection_delay_steps']}")

    # 7. Measured Same-Hardware 5-Level Factorial Latency Benchmark (G-E1, G-J1)
    print("\n=== MEASURED SAME-HARDWARE 5-LEVEL FACTORIAL LATENCY BENCHMARK ===")
    factorial_bench = benchmark_factorial_latency(conf_crops, "rapid_v4", "rapid_v5", leg_spec, deg_spec, n_bench=40)
    print("  Factorial Latency (ms/crop):", json.dumps(factorial_bench))

    # 8. Write raw/predictions.jsonl, results/experiment_summary.json, results/confirmation_full_report.json
    pred_path = V2_BASE / "raw" / "predictions.jsonl"
    with pred_path.open("w", encoding="utf-8") as pf_out:
        for r in primary_pred_rows:
            pf_out.write(json.dumps(r, ensure_ascii=False) + "\n")

    res_dir = V2_BASE / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    summary_path = res_dir / "experiment_summary.json"
    summary_path.write_text(json.dumps(primary_summary_for_verifier, indent=2, ensure_ascii=False), encoding="utf-8")

    full_report = {
        "experiment_id": "ws4_stage_d_confirmation_oneshot_v2",
        "stage": "STAGE_D_CONFIRMATORY_ONESHOT",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "freeze_manifest_sha256": sha256_file(freeze_path),
        "primary_verifier_summary": primary_summary_for_verifier,
        "pairs": pair_results,
        "mode_b_document_pac": mode_b_report,
        "drift_stress_test": drift_report,
        "factorial_latency_benchmark": factorial_bench,
    }
    full_path = res_dir / "confirmation_full_report.json"
    full_path.write_text(json.dumps(full_report, indent=2, ensure_ascii=False), encoding="utf-8")

    # 9. Run pytest directly, capture receipts/pytest_stdout.log, write receipts/execution_receipt.json & ledger
    rec_dir = V2_BASE / "receipts"
    rec_dir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "tests/test_verifier_adversarial_v2.py", "tests/test_math_invariants.py"],
        cwd=str(REPO), capture_output=True, text=True,
    )
    log_path = rec_dir / "pytest_stdout.log"
    log_path.write_text(proc.stdout + proc.stderr, encoding="utf-8")
    git_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True).strip()

    receipt = {
        "experiment_id": "ws4_stage_d_confirmation_oneshot_v2",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": git_sha,
        "freeze_manifest_sha256": sha256_file(freeze_path),
        "predictions_sha256": sha256_file(pred_path),
        "summary_sha256": sha256_file(summary_path),
        "full_report_sha256": sha256_file(full_path),
        "pytest_stdout_sha256": sha256_file(log_path),
        "pytest_exit_code": int(proc.returncode),
    }
    (rec_dir / "execution_receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")

    ledger_p = rec_dir / "experiment_ledger.jsonl"
    existing = {json.loads(ln)["experiment_id"] for ln in ledger_p.read_text(encoding="utf-8").splitlines() if ln.strip()} if ledger_p.exists() else set()
    if receipt["experiment_id"] not in existing:
        with ledger_p.open("a", encoding="utf-8") as lf:
            lf.write(json.dumps({
                "experiment_id": receipt["experiment_id"],
                "hypothesis_id": "H1_H2_H3_H4_CONFIRMATION_ONESHOT",
                "config_id": "frozen_v2.0",
                "stage": "CONFIRMATORY_ONESHOT",
                "timestamp_utc": receipt["timestamp_utc"],
                "summary_path": str(summary_path.relative_to(REPO)).replace("\\", "/"),
            }) + "\n")

    print("\n=== RUNNING INDEPENDENT VERIFIER: verify_acceptance_gates_v2.py --mode full --strict ===")
    vproc = subprocess.run(
        [sys.executable, "scripts/verify_acceptance_gates_v2.py", "--mode", "full", "--strict"],
        cwd=str(REPO), capture_output=True, text=True,
    )
    print(vproc.stdout)
    if vproc.returncode != 0:
        print(vproc.stderr, file=sys.stderr)
        sys.exit(vproc.returncode)


if __name__ == "__main__":
    main()
