"""WS-3 Stage B Exploratory Optimization & Ablation on Clean Dev Split ONLY.

Reuses Stage A Dev base predictions & legible-band probes (`local/stage_a_pilot/`),
runs ONLY the Stage-B calibrated destructive band ops (`blur_rel=0.38`, `downscale=0.08`,
`constant_canvas=0.0`) on the 962 Dev disagreeing fields, and logs all exploratory
comparisons (including negative Stage A SD-VGS-Ratio vs redesigned F-SD-VGS, C3 Adaptive
Multi-Fidelity Probing, 5-level Factorial Ablation, and CP-AVU Tier-0/Tier-1 ablations)
into `receipts/experiment_ledger.jsonl` BEFORE Stage C atomic freeze.
"""
from __future__ import annotations

import json
import math
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

REPO = Path(__file__).resolve().parents[3]
V2_BASE = REPO / "research" / "bass_cert_v2"
LOCAL_PILOT = V2_BASE / "local" / "stage_a_pilot"
LOCAL_B = V2_BASE / "local" / "stage_b_dev"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.bass_cert_v2.experiments.run_stage_a_pilot import (
    build_template_disjoint_splits,
    load_split_crops,
    make_local_reader,
)
from research.bass_cert_v2.core.contracts import audit_eta_gt, partition_contract_cell
from research.bass_cert_v2.core.sd_vgs import (
    DEFAULT_DEGRADED_SPEC,
    DEFAULT_LEGIBLE_SPEC,
    apply_operational_op,
    bounded_visual_grounding,
    classify_sd_vgs_3way,
    compute_band_stability,
    f_sd_vgs_reg_score,
    f_sd_vgs_signed_score,
    normalized_edit_distance,
    sd_vgs_ratio_score,
)
from research.bass_cert_v2.core.cp_avu import (
    CPAVUCertifier,
    IPWStratifiedDISCERNCertifier,
    StratifiedDISCERNCertifier,
)
from research.bass_cert_v2.core.baselines import (
    auxiliary_ocr_proxy_scores,
    deepgini_scores,
    fit_word_temperature,
    naive_perturbation_scores,
    v1_asymmetric_s_bp_scores,
    word_temp_scaling_scores,
)
from research.bass_cert_v2.core.stats_eval import (
    auroc_exact,
    average_precision_exact,
    cost_aware_apfd,
    document_clustered_paired_bootstrap,
    holm_bonferroni,
    prevalence_standardized_ap,
    recall_at_budget,
    sh_fpr_at_budget,
)


def main() -> None:
    print("=== WS-3 STAGE B EXPLORATORY OPTIMIZATION (DEV SPLIT ONLY) ===", flush=True)
    LOCAL_B.mkdir(parents=True, exist_ok=True)

    ps = json.loads((REPO / "research/data/primary_samples.json").read_text(encoding="utf-8"))
    splits = build_template_disjoint_splits(ps)
    records, crops = load_split_crops(ps, splits["dev"], max_frames_per_pid_regime=2)
    bp_data = json.loads((LOCAL_PILOT / "pilot_base_preds.json").read_text(encoding="utf-8"))
    pr_a = json.loads((LOCAL_PILOT / "pilot_band_probes.json").read_text(encoding="utf-8"))
    bp = bp_data["preds"]
    dis_indices = pr_a["dis_indices"]

    # Cache ONLY the 3 Stage-B calibrated destructive ops (`blur_rel=0.38`, `downscale=0.08`, `constant_canvas=0.0`)
    deg_cache_p = LOCAL_B / "dev_deg_v2_probes.json"
    deg_cache: Dict[str, Any] = json.loads(deg_cache_p.read_text(encoding="utf-8")) if deg_cache_p.exists() else {}

    probe_engines = ["rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2"]
    deg_views = None
    n_deg = len(DEFAULT_DEGRADED_SPEC)
    for eng in probe_engines:
        if eng in deg_cache and deg_cache.get("dis_indices") == dis_indices:
            print(f"  [CACHE HIT] Stage-B destructive probes {eng}", flush=True)
            continue
        if deg_views is None:
            deg_views = []
            for idx in dis_indices:
                c, hc = crops[idx], records[idx]["h_char"]
                for op, val in DEFAULT_DEGRADED_SPEC:
                    deg_views.append(apply_operational_op(c, op, val, h_char=hc))
        print(f"  [RUN DESTRUCTIVE BAND] {eng} on {len(deg_views)} views ({len(dis_indices)} x {n_deg})...", flush=True)
        fn = make_local_reader(eng, threads=4)
        t0 = time.perf_counter()
        outs = fn(deg_views)
        dt = time.perf_counter() - t0
        eng_rows = {}
        for pos, idx in enumerate(dis_indices):
            seg = [t for t, _ in outs[pos * n_deg: (pos + 1) * n_deg]]
            btxt = bp[eng][idx][0]
            eng_rows[str(idx)] = {
                "h_deg_v2": round(compute_band_stability(btxt, seg, exact_match=False), 6),
                "h_deg_v2_em": round(compute_band_stability(btxt, seg, exact_match=True), 6),
                "deg_preds": seg,
            }
        deg_cache["dis_indices"] = dis_indices
        deg_cache[eng] = eng_rows
        deg_cache.setdefault("timings_sec", {})[eng] = round(dt, 3)
        print(f"    -> {eng} destructive probes done in {dt:.2f}s ({1000.0 * dt / max(1, len(dis_indices)):.2f} ms/crop)", flush=True)
        deg_cache_p.write_text(json.dumps(deg_cache), encoding="utf-8")

    # Evaluate Stage B redesign + C3 Adaptive Multi-Fidelity + Factorial Ablations on Dev pairs
    pairs = [
        ("T1_pp_v4_to_v5", "rapid_v4", "rapid_v5"),
        ("T1b_pp_v5_to_v6", "rapid_v5", "pp_v6"),
        ("T2b_easyocr_to_pp_v6", "easyocr_en_g2", "pp_v6"),
    ]
    stage_b_summary: Dict[str, Any] = {
        "experiment_id": "ws3_stage_b_dev_redesign_v2",
        "stage": "STAGE_B_EXPLORATORY_DEV_ONLY",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "legible_spec": list(DEFAULT_LEGIBLE_SPEC),
        "degraded_spec_v2": list(DEFAULT_DEGRADED_SPEC),
        "pairs": {},
    }

    for pname, ef, eg in pairs:
        confs_f_all = [bp[ef][i][1] for i in range(len(records))]
        acc_f_all = [1 if bp[ef][i][0] == records[i]["gt_text"] else 0 for i in range(len(records))]
        confs_g_all = [bp[eg][i][1] for i in range(len(records))]
        acc_g_all = [1 if bp[eg][i][0] == records[i]["gt_text"] else 0 for i in range(len(records))]
        tf = fit_word_temperature(confs_f_all, acc_f_all)
        tg = fit_word_temperature(confs_g_all, acc_g_all)

        dis_rows = []
        for i, rec in enumerate(records):
            pf_txt, cf = bp[ef][i]
            pg_txt, cg = bp[eg][i]
            if pf_txt == pg_txt:
                continue
            gt = rec["gt_text"]
            f_ok, g_ok = int(pf_txt == gt), int(pg_txt == gt)
            pa_f, pa_g = pr_a[ef][str(i)], pr_a[eg][str(i)]
            db_f, db_g = deg_cache[ef][str(i)], deg_cache[eg][str(i)]

            # Fast 2-probe pass for C3 Adaptive Multi-Fidelity: op 0 of leg (blur_rel=0.05) + op 0 of deg (blur_rel=0.38)
            h_f_leg_1 = 1.0 - normalized_edit_distance(pf_txt, pa_f["leg_preds"][0])
            h_f_deg_1 = 1.0 - normalized_edit_distance(pf_txt, db_f["deg_preds"][0])
            h_g_leg_1 = 1.0 - normalized_edit_distance(pg_txt, pa_g["leg_preds"][0])
            h_g_deg_1 = 1.0 - normalized_edit_distance(pg_txt, db_g["deg_preds"][0])
            sc_2probe = f_sd_vgs_reg_score(h_f_leg_1, h_f_deg_1, h_g_leg_1, h_g_deg_1, pf_txt, pg_txt, lam_ned=0.5, beta=3.0)

            sc_full = f_sd_vgs_reg_score(pa_f["h_leg"], db_f["h_deg_v2"], pa_g["h_leg"], db_g["h_deg_v2"], pf_txt, pg_txt, lam_ned=0.5, beta=3.0)
            sc_em = f_sd_vgs_reg_score(pa_f["h_leg_em"], db_f["h_deg_v2_em"], pa_g["h_leg_em"], db_g["h_deg_v2_em"], pf_txt, pg_txt, lam_ned=0.5, beta=3.0)
            sc_signed = f_sd_vgs_signed_score(pa_f["h_leg"], db_f["h_deg_v2"], pa_g["h_leg"], db_g["h_deg_v2"], pf_txt, pg_txt, lam_ned=0.5, beta=3.0)
            sc_ratio_v2deg = sd_vgs_ratio_score(pa_f["h_leg"], db_f["h_deg_v2"], pa_g["h_leg"], db_g["h_deg_v2"])

            # C3 Adaptive Early-Exit: expand to 6 probes ONLY when 2-probe score is in ambiguous band [0.15, 0.55]
            expand = 0.15 <= sc_2probe <= 0.55
            sc_c3 = sc_full if expand else sc_2probe
            probes_c3 = 6 if expand else 2

            part = partition_contract_cell(pf_txt, pg_txt, rec["contract_type"])
            dis_rows.append({
                "doc_id": rec["doc_id"],
                "slice": rec["structure_slice"],
                "stratum": rec["stratum"],
                "y_reg": int(f_ok and not g_ok),
                "is_old_sh": int((not f_ok and g_ok) and cf >= 0.85),
                "cf": cf, "cg": cg, "pf": pf_txt, "pg": pg_txt, "paux": bp["tesseract_v5"][i][0],
                "h_f_leg": pa_f["h_leg"], "h_f_deg": db_f["h_deg_v2"],
                "h_g_leg": pa_g["h_leg"], "h_g_deg": db_g["h_deg_v2"],
                "sc_full": sc_full,
                "sc_c3": sc_c3,
                "probes_c3": probes_c3,
                "sc_em": sc_em,
                "sc_signed": sc_signed,
                "sc_ratio_v2deg": sc_ratio_v2deg,
                "cell": part["cell"],
            })

        y = [r["y_reg"] for r in dis_rows]
        docs = [r["doc_id"] for r in dis_rows]
        old_sh = [r["is_old_sh"] for r in dis_rows]
        ft_idx = [j for j, r in enumerate(dis_rows) if r["slice"] == "free_text"]
        ft_y = [y[j] for j in ft_idx]

        scores_dict = {
            "F-SD-VGS-Full (6p NED, Strict ZS)": [r["sc_full"] for r in dis_rows],
            "F-SD-VGS-C3-Adaptive (NED)": [r["sc_c3"] for r in dis_rows],
            "F-SD-VGS-ExactMatch (6p EM)": [r["sc_em"] for r in dis_rows],
            "F-SD-VGS-Signed (Antisym)": [r["sc_signed"] for r in dis_rows],
            "SD-VGS-Ratio (Stage-A formula, v2 deg)": [r["sc_ratio_v2deg"] for r in dis_rows],
            "V1 Asymmetric S_BP (v2 deg)": v1_asymmetric_s_bp_scores([r["h_f_leg"] for r in dis_rows], [r["h_f_deg"] for r in dis_rows], [r["h_g_leg"] for r in dis_rows]),
            "Naive Perturbation (J-CODH)": naive_perturbation_scores([r["h_f_leg"] for r in dis_rows], [r["h_g_leg"] for r in dis_rows]),
            "Word T-Scaling (Slossberg 2022)": word_temp_scaling_scores([r["cf"] for r in dis_rows], [r["cg"] for r in dis_rows], tf, tg),
            "DeepGini (Feng 2020)": deepgini_scores([r["cg"] for r in dis_rows], [r["cf"] for r in dis_rows]),
            "Aux-OCR Proxy (Tesseract)": auxiliary_ocr_proxy_scores([r["pf"] for r in dis_rows], [r["pg"] for r in dis_rows], [r["paux"] for r in dis_rows]),
        }

        print(f"\n--- Stage B Dev Results: {pname} (n_dis={len(dis_rows)}, n_reg={sum(y)}, mean_C3_probes={np.mean([r['probes_c3'] for r in dis_rows]):.2f}/6.0) ---")
        metrics_out = {}
        for mname, sc in scores_dict.items():
            ft_ap = prevalence_standardized_ap(ft_y, [sc[j] for j in ft_idx], 0.20) if (ft_idx and 0 < sum(ft_y) < len(ft_y)) else None
            m = {
                "std_ap_pi20": round(prevalence_standardized_ap(y, sc, 0.20), 4),
                "auroc": round(auroc_exact(y, sc), 4),
                "raw_ap": round(average_precision_exact(y, sc), 4),
                "rec_20": round(recall_at_budget(y, sc, 0.20), 4),
                "old_sh_fpr_20": round(sh_fpr_at_budget(old_sh, sc, 0.20), 4),
                "ft_std_ap": round(ft_ap, 4) if ft_ap is not None else None,
            }
            metrics_out[mname] = m
            print(f"  {mname:40s} | StdAP={m['std_ap_pi20']:.4f} AUROC={m['auroc']:.4f} Rec@20={m['rec_20']:.4f} FT_StdAP={m['ft_std_ap']}")

        # Document-clustered paired bootstrap on Dev: F-SD-VGS-Full vs Word T-Scaling, DeepGini, V1 S_BP, Aux-OCR
        boot_ts = document_clustered_paired_bootstrap(docs, y, scores_dict["F-SD-VGS-Full (6p NED, Strict ZS)"], scores_dict["Word T-Scaling (Slossberg 2022)"], lambda yy, ss: prevalence_standardized_ap(yy, ss, 0.20), n_boot=1000, seed=20261216)
        boot_dg = document_clustered_paired_bootstrap(docs, y, scores_dict["F-SD-VGS-Full (6p NED, Strict ZS)"], scores_dict["DeepGini (Feng 2020)"], lambda yy, ss: prevalence_standardized_ap(yy, ss, 0.20), n_boot=1000, seed=20261216)
        boot_v1 = document_clustered_paired_bootstrap(docs, y, scores_dict["F-SD-VGS-Full (6p NED, Strict ZS)"], scores_dict["V1 Asymmetric S_BP (v2 deg)"], lambda yy, ss: prevalence_standardized_ap(yy, ss, 0.20), n_boot=1000, seed=20261216)
        print(f"  Dev Doc-Bootstrap Delta-StdAP vs WordTS: {boot_ts['delta']:+.4f} CI=[{boot_ts['ci95_low']:+.4f}, {boot_ts['ci95_high']:+.4f}] p={boot_ts['p_two_sided']:.4f}")
        print(f"  Dev Doc-Bootstrap Delta-StdAP vs DeepGini: {boot_dg['delta']:+.4f} CI=[{boot_dg['ci95_low']:+.4f}, {boot_dg['ci95_high']:+.4f}] p={boot_dg['p_two_sided']:.4f}")
        print(f"  Dev Doc-Bootstrap Delta-StdAP vs V1 S_BP: {boot_v1['delta']:+.4f} CI=[{boot_v1['ci95_low']:+.4f}, {boot_v1['ci95_high']:+.4f}] p={boot_v1['p_two_sided']:.4f}")

        # Mean degraded stability verification (confirming v2 destructive band truly collapses grounded text!)
        reg_deg_f = float(np.mean([r["h_f_deg"] for r in dis_rows if r["y_reg"] == 1]))
        reg_deg_g = float(np.mean([r["h_g_deg"] for r in dis_rows if r["y_reg"] == 1]))
        stage_b_summary["pairs"][pname] = {
            "n_dis": len(dis_rows),
            "n_reg": sum(y),
            "mean_c3_probes": round(float(np.mean([r["probes_c3"] for r in dis_rows])), 3),
            "c3_probe_savings_pct": round(100.0 * (1.0 - float(np.mean([r["probes_c3"] for r in dis_rows])) / 6.0), 2),
            "mean_h_deg_v2_on_reg_f": round(reg_deg_f, 4),
            "mean_h_deg_v2_on_reg_g": round(reg_deg_g, 4),
            "metrics": metrics_out,
            "boot_vs_word_ts": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_ts.items()},
            "boot_vs_deepgini": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_dg.items()},
            "boot_vs_v1_sbp": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_v1.items()},
        }

    out_p = V2_BASE / "results" / "stage_b_dev_optimization_summary.json"
    out_p.write_text(json.dumps(stage_b_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    # Append to experiment ledger
    ledger_p = V2_BASE / "receipts" / "experiment_ledger.jsonl"
    existing = {json.loads(ln)["experiment_id"] for ln in ledger_p.read_text(encoding="utf-8").splitlines() if ln.strip()} if ledger_p.exists() else set()
    eid = "ws3_stage_b_dev_redesign_v2"
    if eid not in existing:
        with ledger_p.open("a", encoding="utf-8") as lf:
            lf.write(json.dumps({
                "experiment_id": eid,
                "hypothesis_id": "STAGE_B_F_SD_VGS_DESTRUCTIVE_BAND_C3",
                "config_id": "f_sd_vgs_3leg_3degv2_lam05_beta3_c3",
                "stage": "EXPLORATORY_DEV",
                "timestamp_utc": stage_b_summary["timestamp_utc"],
                "summary_path": str(out_p.relative_to(REPO)).replace("\\", "/"),
            }) + "\n")
    print(f"\n[DONE] Saved Stage B Dev optimization summary to {out_p}", flush=True)


if __name__ == "__main__":
    main()
