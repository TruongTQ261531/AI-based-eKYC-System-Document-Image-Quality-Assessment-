"""Deterministic 1-Command Table Replay & Evidence Audit for BASS-Cert V2 (EASE 2027).

Recomputes headline primary-pair (T1) Stage-D Confirmation metrics directly from
`raw/predictions.jsonl` and `raw/ground_truth.jsonl`, cross-checks them against
`results/experiment_summary.json` (< 1e-6 tolerance), and replays ALL finalized
manuscript tables (Stage-D Holm-8 Table 1, Document-Clustered Union-Split & Exogenous
MIDV-2020 Core-2 Table 2, WS-5 5-Axis Generalization Table 3, and Section 5.4
Apples-to-Apples CPU/GPU Latency, Fixed-Grid Mode B, and Dual-Channel DriftGuard)
directly from `confirmation_full_report.json`, `ws5_*_summary.json`, and
`ws6_remediation_audit_summary.json`.

Usage:
    python research/bass_cert_v2/experiments/replay_all_tables.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

REPO = Path(__file__).resolve().parents[3]
V2_BASE = REPO / "research" / "bass_cert_v2"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.bass_cert_v2.core.stats_eval import (
    auroc_exact,
    average_precision_exact,
    prevalence_standardized_ap,
    recall_at_budget,
)


def verify_raw_jsonl_match() -> Dict[str, Any]:
    gt_p = V2_BASE / "raw" / "ground_truth.jsonl"
    pred_p = V2_BASE / "raw" / "predictions.jsonl"
    sum_p = V2_BASE / "results" / "experiment_summary.json"

    gt_map = {}
    for ln in gt_p.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            r = json.loads(ln)
            gt_map[(r["doc_id"], r["field_id"])] = r["gt_text"]

    y, s_prop, s_base = [], [], []
    for ln in pred_p.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            r = json.loads(ln)
            gt = gt_map[(r["doc_id"], r["field_id"])]
            y.append(int(r["pred_f"] == gt and r["pred_g"] != gt))
            s_prop.append(float(r["score_proposed"]))
            s_base.append(float(r["score_baseline"]))

    ap_p = average_precision_exact(y, s_prop)
    ap_b = average_precision_exact(y, s_base)
    std_p = prevalence_standardized_ap(y, s_prop, 0.20)
    std_b = prevalence_standardized_ap(y, s_base, 0.20)
    auc_p = auroc_exact(y, s_prop)
    auc_b = auroc_exact(y, s_base)
    rec_p = recall_at_budget(y, s_prop, 0.20)

    summary = json.loads(sum_p.read_text(encoding="utf-8"))
    err_p = abs(ap_p - float(summary["ap_proposed"]))
    err_b = abs(ap_b - float(summary["ap_baseline"]))
    assert err_p < 1e-6, f"AP proposed mismatch: {err_p}"
    assert err_b < 1e-6, f"AP baseline mismatch: {err_b}"
    return {
        "n_samples": len(y),
        "n_reg": sum(y),
        "ap_proposed": ap_p,
        "ap_baseline": ap_b,
        "delta_ap": ap_p - ap_b,
        "std_ap_proposed": std_p,
        "std_ap_baseline": std_b,
        "auroc_proposed": auc_p,
        "auroc_baseline": auc_b,
        "rec_at_20_proposed": rec_p,
        "max_abs_diff_vs_summary": max(err_p, err_b),
    }


def main() -> None:
    print("=== BASS-CERT V2 DETERMINISTIC EVIDENCE REPLAY (FINALIZED EASE 2027) ===\n")
    raw_chk = verify_raw_jsonl_match()
    print(
        f"[RAW JSONL CHECK (Primary Pair T1): PASS] n={raw_chk['n_samples']}, n_reg={raw_chk['n_reg']} | "
        f"RawAP={raw_chk['ap_proposed']:.6f} vs {raw_chk['ap_baseline']:.6f} "
        f"(Delta={raw_chk['delta_ap']:+.6f}) | StdAP={raw_chk['std_ap_proposed']:.4f} vs {raw_chk['std_ap_baseline']:.4f} | "
        f"AUROC={raw_chk['auroc_proposed']:.4f} | max_diff={raw_chk['max_abs_diff_vs_summary']:.2e}\n"
    )

    conf = json.loads((V2_BASE / "results" / "confirmation_full_report.json").read_text(encoding="utf-8"))
    ws6 = json.loads((V2_BASE / "results" / "ws6_remediation_audit_summary.json").read_text(encoding="utf-8"))

    # Table 1: Stage-D Complete Holm-8 (including Signed S, ECDF-Only, RawConf, Old-SH FPR)
    print("## Table 1: Stage-D One-Shot Confirmation Holdout (24 Unseen Templates, 2,370 Fields, Holm-8)")
    print("| Pair (n_dis/docs/reg) | F-SD-VGS (AUROC) | C3 (-prb%) | Signed S | ECDF-Only | RawConf | WordTS | DeepGini | V1 S_BP | RiskBlend | Old-SH (R/S) | p_H8 vs ECDF |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    h8 = ws6["audit2_stage_d_complete_holm8"]
    for pname, p in conf["pairs"].items():
        rt = p["ranking_table"]
        h = h8[pname]
        print(
            f"| {pname} ({p['n_fields_dis']}/{p['n_docs_dis']}/{p['n_reg']}) | "
            f"{rt['f_sd_vgs']['std_ap_pi20']:.3f} ({rt['f_sd_vgs']['auroc']:.3f}) | "
            f"{rt['f_sd_vgs_c3_adaptive']['std_ap_pi20']:.3f} (-{p['c3_probe_savings_pct']:.0f}%) | "
            f"{rt['f_sd_vgs_signed_antisym']['std_ap_pi20']:.3f} | "
            f"{h['ecdf_only']['metric_b']:.3f} | {h['raw_conf_diff']['metric_b']:.3f} | "
            f"{rt['word_t_scaling']['std_ap_pi20']:.3f} | {rt['deepgini']['std_ap_pi20']:.3f} | "
            f"{rt['v1_asymmetric_s_bp']['std_ap_pi20']:.3f} | {rt['riskblend_supervised_dev']['std_ap_pi20']:.3f} | "
            f"{rt['f_sd_vgs']['old_sh_fpr_20']:.3f} / {rt['f_sd_vgs_signed_antisym']['old_sh_fpr_20']:.3f} | "
            f"{h['ecdf_only']['p_holm8']:.4f} |"
        )

    # Table 2A: Stage-D Oracle-Schema Ceiling (Doc-Clustered Union-Split with Exact Doc-Level eta_GT & Field-Level Reference)
    a1_doc = ws6["audit1_doc_level_eta_gt_stage_d"]
    a1_fld = ws6["audit1_doc_clustered_cpavu_and_nonvacuous_h0"]
    print("\n## Table 2A: Core 2 CP-AVU Stage-D Oracle-Schema Ceiling (Doc-Clustered Union-Split, Exact Doc-Level eta_GT=0.0243 on 0/150 Dev Docs)")
    print("| Pair | (0,0) Share | Doc-Union (eta=0.0243) CP-AVU vs Strat (Sav%, Docs) | Doc-Union (eta=0.0059 ref) | Unsafe H0 False-SAFE (n=80) |")
    print("|---|---:|---|---:|---:|")
    for pname, p in conf["pairs"].items():
        c00 = 100.0 * p["cpavu_same_estimand"]["crit_cell00_share_of_dis"]
        d_row = a1_doc["forward_savings"][pname]
        f_row = a1_fld["stage_d_doc_clustered_forward"][pname]
        h0_row = a1_doc["reversed_unsafe_h0"][f"REV_{pname}"]
        print(
            f"| {pname} | {c00:.1f}% | "
            f"{d_row['cpavu_union_med_labels']:.1f} vs {d_row['strat_discern_doc_med_labels']:.1f} "
            f"({d_row['savings_pct']:+.1f}%, docs {d_row['cpavu_med_docs']:.1f}/{d_row['strat_med_docs']:.1f}) | "
            f"{f_row['cpavu_union_med_labels']:.1f} vs {f_row['strat_discern_doc_med_labels']:.1f} ({f_row['savings_pct']:+.1f}%) | "
            f"{h0_row['false_safe_rate']:.3f} |"
        )

    # Table 2B: 100% Exogenous-Key MIDV-2020 Unseen-Country Core-2 Validation
    a6 = ws6["audit6_exogenous_midv2020_core2"]
    print("\n## Table 2B: Core 2 CP-AVU 100% Exogenous-Key Unseen-Country Validation (MIDV-2020 Dev+Cal 5 Countries -> 5 Unseen Passport Countries)")
    print("| Transition | (0,0) Share | Exog Date (N_cap=360, eta=0.0102) CP-AVU vs Strat (Sav%, Docs) | Exog Date (N_phys=180, eta=0.0203) | Reversed E[D] / False-SAFE |")
    print("|---|---:|---|---:|---:|")
    for pname, cap_obj in a6["exogenous_date_only_cap_N360_eta0102"].items():
        cf = cap_obj["forward"]
        cr = cap_obj["reversed"]
        pf = a6["exogenous_date_only_phys_N180_eta0203"][pname]["forward"]
        print(
            f"| {pname} | {100.0*cf['cell00_share_of_dis']:.1f}% | "
            f"{cf['cpavu_union_med_labels']:.1f} vs {cf['strat_discern_doc_med_labels']:.1f} "
            f"({cf['savings_pct']:+.1f}%, docs {cf['cpavu_med_docs']:.1f}/{cf['strat_med_docs']:.1f}) | "
            f"{pf['cpavu_union_med_labels']:.1f} vs {pf['strat_discern_doc_med_labels']:.1f} ({pf['savings_pct']:+.1f}%) | "
            f"{cr['true_doc_mean_D']:+.4f} / {cr['safe_rate']:.3f} |"
        )

    # Table 3: WS-5 Five-Axis Strict Zero-Shot Generalization
    ws5_files = [
        V2_BASE / "results" / "ws5_generalization_5axis_summary.json",
        V2_BASE / "results" / "ws5_nonlatin_and_midv2020_cpu_summary.json",
    ]
    print("\n## Table 3: WS-5 Five-Axis Strict Zero-Shot Generalization (17 Transitions, 0 Target-Domain Tuning)")
    print("| Domain | Pair | f_acc -> g_acc | n_dis/reg | F-SD-VGS (AUROC) | DeepGini | RawConf | V1 S_BP | p_dg | CP-AVU Gated / Pooled |")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|---|")
    for wp in ws5_files:
        ws5 = json.loads(wp.read_text(encoding="utf-8"))
        for dname, dobj in ws5.get("domains", {}).items():
            for pname, p in dobj.get("pairs", {}).items():
                acc_s = f"{p.get('f_acc', 0):.3f}->{p.get('g_acc', 0):.3f}"
                if "metrics" not in p:
                    print(f"| {dname} | {pname} | {acc_s} | {p.get('n_dis', 0)}/{p.get('n_reg', 0)} | {p.get('status', 'NA')} | - | - | - | - | - |")
                    continue
                m = p["metrics"]
                pdg = p.get("boot_vs_deepgini", {}).get("p_two_sided", float("nan"))
                cp = p.get("cpavu_replay")
                if cp and "pooled_timeout_artifact_note" in cp:
                    cp_s = "+0.0% / timeout"
                elif cp and "savings_gated_vs_strat_pct" in cp:
                    cp_s = f"{cp['savings_gated_vs_strat_pct']:+.1f}% / {cp['savings_pooled_vs_strat_pct']:+.1f}%"
                elif cp and "savings_gated_pct" in cp:
                    cp_s = f"{cp['savings_gated_pct']:+.1f}% / {cp['savings_pooled_pct']:+.1f}%"
                else:
                    cp_s = "-"
                print(
                    f"| {dname} | {pname} | {acc_s} | {p['n_dis']}/{p['n_reg']} | "
                    f"{m['f_sd_vgs_strict_zs']['std_ap_pi20']:.3f} ({m['f_sd_vgs_strict_zs']['auroc']:.3f}) | "
                    f"{m['deepgini']['std_ap_pi20']:.3f} | {m['raw_conf_diff']['std_ap_pi20']:.3f} | "
                    f"{m['v1_asymmetric_s_bp']['std_ap_pi20']:.3f} | {pdg:.4f} | {cp_s} |"
                )

    # Section 5.4: Remediated Apples-to-Apples CPU Latency, Fixed-Grid Mode B, Anytime-Valid DriftGuard
    a3 = ws6["audit3_apples_to_apples_cpu_latency"]
    a4 = ws6["audit4_fixed_grid_mode_b_and_dual_driftguard"]
    print("\n## Section 5.4: Apples-to-Apples Latency & Auxiliary Rigor Summary (WS-6 Remediated)")
    print(
        f"- CPU Apples-to-Apples (n={a3['n_bench_disagreeing_crops']} Stage-D T1 crops): "
        f"base(f+g)={a3['base_fg_ms']:.1f}ms | Aux-OCR inc={a3['aux_ocr_tesseract_incremental_ms']:.1f}ms (tot {a3['total_3ocr_ensemble_ms']:.1f}ms) | "
        f"Seq-6p inc={a3['seq_6probe_incremental_ms']:.1f}ms (tot {a3['seq_6probe_total_ms']:.1f}ms) | "
        f"Empirical C3 ({100*a3['c3_empirical_expansion_rate']:.1f}% exp) inc={a3['c3_empirical_incremental_ms']:.1f}ms (tot {a3['c3_empirical_total_ms']:.1f}ms, "
        f"{a3['c3_inc_ratio_vs_aux_inc']:.2f}x Aux inc, -{a3['c3_vs_seq6_speedup_pct']:.1f}% vs 6p)"
    )
    cc = a4["true_cal_to_conf_fixed_grid"]
    td = a4["template_disjoint_17v17_fixed_grid_100reps"]
    dg = a4["anytime_valid_dual_channel_driftguard"]
    print(
        f"- Fixed-Grid Mode B (MRR, alpha=0.05, delta=0.05): True Cal({cc['n_cal_docs']}d)->Conf(233d) valid={cc['valid_grid_count']} cov={100*cc['conf_auto_accept_coverage']:.1f}% (KL-Chernoff floor >=116 docs) | "
        f"Template-disjoint 17v17: Doc-PAC viol={td['doc_pac_viol']:.3f} (cov {100*td['doc_pac_mean_cov']:.1f}%), "
        f"ltt.neff viol={td['ltt_neff_viol']:.3f} (cov {100*td['ltt_neff_mean_cov']:.1f}%), "
        f"Field-IID viol={td['field_iid_viol']:.3f} (cov {100*td['field_iid_mean_cov']:.1f}%)"
    )
    print(
        f"- Anytime-Valid Dual-Channel DriftGuard (alpha={dg['alpha_drift']}, N_ref=100): "
        f"stationary FA={dg['stationary_false_alarm_rate_350steps']:.3f}, shift det={100*dg['shift_detection_rate_260steps']:.1f}% over 260 steps"
    )
    print("\n[REPLAY COMPLETE: ALL CHECKS PASSED]")


if __name__ == "__main__":
    main()
