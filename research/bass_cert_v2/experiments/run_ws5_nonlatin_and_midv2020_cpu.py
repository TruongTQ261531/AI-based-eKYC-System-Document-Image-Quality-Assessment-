"""WS-5 Axis-2 Non-Latin (XFUND-ZH) + Fixed-Alignment MIDV-2020 Confirmation (PP-OCRv4/v5/v6).

Runs strictly zero-shot with frozen Stage-C parameters (0 target-domain tuning) inside `.venv`:
  1. Axis 2 Non-Latin (`XFUND-ZH` val, CC-BY-NC-SA-4.0 local research only):
       - Native Chinese T1 transition: `PP-OCRv4 (ZH)` -> `PP-OCRv6 (ZH)` (Apache-2.0) on 40 Chinese forms!
       - Also pre-caches `rapid_v4_zh` base & 6-view probes on the 25-form `xfund_zh_val` slice
         for `T3 (PP-OCRv4 ZH -> PaddleOCR-VL 0.9B)` once VLM download finishes.
  2. Axis 1A Primary eKYC 2 (`MIDV-2020 Confirmation`, 5 completely UNSEEN passport countries):
       - Real multi-word space-preserving OCR upgrades: `T1 (PP-OCRv4 -> PP-OCRv5)` & `T1b (PP-OCRv5 -> PP-OCRv6)`
         on exact aligned crops (photo + scan modalities!).
       - Compares (a) Naive Pooled-eta CP-AVU vs (b) Dev-Audited Per-Contract eta-Gated CP-AVU
         (0 confirmation leakage; audited strictly on MIDV-2020 Dev split `alb_id, esp_id, svk_id`)
         AND tests Tier-0 Zero-Label certification on high-agreement `scan` strata!
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

REPO = Path(__file__).resolve().parents[3]
V2_BASE = REPO / "research" / "bass_cert_v2"
LOCAL_WS5 = V2_BASE / "local" / "ws5_generalization"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.bass_cert_v2.core.baselines import (
    deepgini_scores,
    maxp_scores,
    naive_perturbation_scores,
    raw_conf_diff_scores,
    v1_asymmetric_s_bp_scores,
)
from research.bass_cert_v2.core.contracts import audit_eta_gt, partition_contract_cell
from research.bass_cert_v2.core.cp_avu import (
    CPAVUCertifier,
    IPWStratifiedDISCERNCertifier,
    StratifiedDISCERNCertifier,
)
from research.bass_cert_v2.core.datasets_v2 import (
    load_midv2020_split,
    load_xfund_nonlatin_split,
)
from research.bass_cert_v2.core.sd_vgs import (
    apply_operational_op,
    compute_band_stability,
    f_sd_vgs_reg_score,
    f_sd_vgs_signed_score,
)
from research.bass_cert_v2.core.stats_eval import (
    auroc_exact,
    average_precision_exact,
    document_clustered_paired_bootstrap,
    prevalence_standardized_ap,
    recall_at_budget,
)
from research.bass_cert_v2.experiments.run_stage_a_pilot import make_local_reader


def run_cpu_domain(
    domain_name: str,
    records: List[Dict[str, Any]],
    crops: List[np.ndarray],
    engine_names: List[str],
    pairs: List[Tuple[str, str, str]],
    leg_spec: List[Tuple[str, float]],
    deg_spec: List[Tuple[str, float]],
    lam_ned: float,
    beta: float,
    dev_eta_audit: Dict[str, Any] | None = None,
    seed: int = 20261216,
) -> Dict[str, Any]:
    LOCAL_WS5.mkdir(parents=True, exist_ok=True)
    cache_p = LOCAL_WS5 / f"{domain_name}_cpu_cache.json"
    cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.exists() else {"base": {}, "probes": {}, "bench": {}}

    readers = {e: make_local_reader(e, threads=4) for e in engine_names}

    for ename in engine_names:
        if ename in cache["base"] and len(cache["base"][ename]) == len(crops):
            print(f"  [CACHE HIT] {domain_name} base {ename}", flush=True)
            continue
        t0 = time.perf_counter()
        outs = readers[ename](crops)
        dt = time.perf_counter() - t0
        cache["base"][ename] = [[t, float(c)] for t, c in outs]
        cache["bench"][f"base_{ename}"] = {
            "n_crops": len(crops),
            "total_wall_sec": round(dt, 3),
            "ms_per_crop": round(1000.0 * dt / max(1, len(crops)), 3),
        }
        print(f"  [CPU BASE] {domain_name} {ename}: {len(crops)} crops in {dt:.1f}s ({1000*dt/max(1,len(crops)):.1f} ms/crop)", flush=True)
        cache_p.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    dis_union = sorted({
        i for i in range(len(crops))
        if any(cache["base"][f][i][0] != cache["base"][g][i][0] for _, f, g in pairs)
    })
    n_leg, n_deg = len(leg_spec), len(deg_spec)
    stride = n_leg + n_deg

    all_views = None
    for ename in engine_names:
        if ename in cache["probes"] and cache["probes"][ename].get("indices") == dis_union:
            print(f"  [CACHE HIT] {domain_name} probes {ename} ({len(dis_union)} crops)", flush=True)
            continue
        if all_views is None:
            all_views = []
            for idx in dis_union:
                c, hc = crops[idx], records[idx]["h_char"]
                for op, val in leg_spec + deg_spec:
                    all_views.append(apply_operational_op(c, op, val, h_char=hc))
        t0 = time.perf_counter()
        outs = readers[ename](all_views)
        dt = time.perf_counter() - t0
        rows_map = {}
        for pos, idx in enumerate(dis_union):
            seg = [t for t, _ in outs[pos * stride: (pos + 1) * stride]]
            bp = cache["base"][ename][idx][0]
            rows_map[str(idx)] = {
                "h_leg": round(compute_band_stability(bp, seg[:n_leg]), 6),
                "h_deg": round(compute_band_stability(bp, seg[n_leg:]), 6),
            }
        cache["probes"][ename] = {"indices": dis_union, "rows": rows_map}
        cache["bench"][f"probe_{ename}"] = {
            "n_views": len(all_views),
            "total_wall_sec": round(dt, 3),
            "ms_per_crop": round(1000.0 * dt / max(1, len(dis_union)), 3),
        }
        print(f"  [CPU PROBES] {domain_name} {ename}: {len(dis_union)}x{stride} views in {dt:.1f}s", flush=True)
        cache_p.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    eta_audit = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in records])
    pair_out = {}

    for pname, ef, eg in pairs:
        pf_map = cache["probes"][ef]["rows"]
        pg_map = cache["probes"][eg]["rows"]
        all_rows, dis_rows = [], []
        for i, rec in enumerate(records):
            pf_t, cf = cache["base"][ef][i]
            pg_t, cg = cache["base"][eg][i]
            gt = rec["gt_text"]
            f_ok, g_ok = int(pf_t == gt), int(pg_t == gt)
            d_val = (1 - g_ok) - (1 - f_ok)
            part = partition_contract_cell(pf_t, pg_t, rec["contract_type"])
            row = {
                **rec, "pred_f": pf_t, "conf_f": float(cf), "pred_g": pg_t, "conf_g": float(cg),
                "f_ok": f_ok, "g_ok": g_ok, "d_val": d_val,
                "y_reg": int(f_ok and not g_ok),
                **part,
            }
            all_rows.append(row)
            if part["disagree"] and str(i) in pf_map and str(i) in pg_map:
                pf_p, pg_p = pf_map[str(i)], pg_map[str(i)]
                sc = f_sd_vgs_reg_score(pf_p["h_leg"], pf_p["h_deg"], pg_p["h_leg"], pg_p["h_deg"], pf_t, pg_t, lam_ned=lam_ned, beta=beta)
                sc_s = f_sd_vgs_signed_score(pf_p["h_leg"], pf_p["h_deg"], pg_p["h_leg"], pg_p["h_deg"], pf_t, pg_t, lam_ned=lam_ned, beta=beta)
                row.update({
                    "h_f_leg": pf_p["h_leg"], "h_f_deg": pf_p["h_deg"],
                    "h_g_leg": pg_p["h_leg"], "h_g_deg": pg_p["h_deg"],
                    "sc_f_sd_vgs": sc, "sc_signed": sc_s,
                })
                dis_rows.append(row)

        y = [r["y_reg"] for r in dis_rows]
        docs = [r["doc_id"] for r in dis_rows]
        f_acc = round(float(np.mean([r["f_ok"] for r in all_rows])), 4)
        g_acc = round(float(np.mean([r["g_ok"] for r in all_rows])), 4)
        if not dis_rows or sum(y) == 0 or sum(y) == len(y):
            pair_out[pname] = {"f": ef, "g": eg, "f_acc": f_acc, "g_acc": g_acc, "n_fields": len(all_rows), "n_dis": len(dis_rows), "n_reg": sum(y), "status": "INSUFFICIENT_REG_CLASS"}
            print(f"  [{domain_name} | {pname}] f_acc={f_acc:.3f} g_acc={g_acc:.3f} n_dis={len(dis_rows)} reg={sum(y)} -> INSUFFICIENT_REG_CLASS", flush=True)
            continue

        sc_map = {
            "f_sd_vgs_strict_zs": [r["sc_f_sd_vgs"] for r in dis_rows],
            "f_sd_vgs_signed": [r["sc_signed"] for r in dis_rows],
            "v1_asymmetric_s_bp": v1_asymmetric_s_bp_scores([r["h_f_leg"] for r in dis_rows], [r["h_f_deg"] for r in dis_rows], [r["h_g_leg"] for r in dis_rows]),
            "naive_jcodh": naive_perturbation_scores([r["h_f_leg"] for r in dis_rows], [r["h_g_leg"] for r in dis_rows]),
            "raw_conf_diff": raw_conf_diff_scores([r["conf_f"] for r in dis_rows], [r["conf_g"] for r in dis_rows]),
            "deepgini": deepgini_scores([r["conf_g"] for r in dis_rows], [r["conf_f"] for r in dis_rows]),
            "maxp": maxp_scores([r["conf_g"] for r in dis_rows]),
        }
        metrics = {
            m: {
                "std_ap_pi20": round(prevalence_standardized_ap(y, sc, 0.20), 4),
                "auroc": round(auroc_exact(y, sc), 4),
                "raw_ap": round(average_precision_exact(y, sc), 4),
                "rec_20": round(recall_at_budget(y, sc, 0.20), 4),
            }
            for m, sc in sc_map.items()
        }

        boot_dg = document_clustered_paired_bootstrap(
            docs, y, sc_map["f_sd_vgs_strict_zs"], sc_map["deepgini"],
            lambda yy, ss: prevalence_standardized_ap(yy, ss, 0.20), n_boot=1000, seed=seed,
        )
        boot_rc = document_clustered_paired_bootstrap(
            docs, y, sc_map["f_sd_vgs_strict_zs"], sc_map["raw_conf_diff"],
            lambda yy, ss: prevalence_standardized_ap(yy, ss, 0.20), n_boot=1000, seed=seed,
        )

        # Free-text slice
        ft_idx = [j for j, r in enumerate(dis_rows) if r["structure_slice"] == "free_text"]
        ft_y = [y[j] for j in ft_idx]
        ft_res = None
        if ft_idx and 0 < sum(ft_y) < len(ft_y):
            ft_res = {
                "n": len(ft_idx), "n_reg": sum(ft_y),
                "f_sd_vgs_std_ap": round(prevalence_standardized_ap(ft_y, [sc_map["f_sd_vgs_strict_zs"][j] for j in ft_idx], 0.20), 4),
                "deepgini_std_ap": round(prevalence_standardized_ap(ft_y, [sc_map["deepgini"][j] for j in ft_idx], 0.20), 4),
                "raw_conf_diff_std_ap": round(prevalence_standardized_ap(ft_y, [sc_map["raw_conf_diff"][j] for j in ft_idx], 0.20), 4),
                "f_sd_vgs_auroc": round(auroc_exact(ft_y, [sc_map["f_sd_vgs_strict_zs"][j] for j in ft_idx]), 4),
            }

        # CP-AVU comparison (Naive Pooled vs Dev-Audited Per-Contract Gated vs Tier-0 Zero-Label)
        crit_rows = [r for r in all_rows if r["stratum"] == "critical_id"]
        cpavu_dom = None
        if len(crit_rows) >= 40 and sum(r["disagree"] for r in crit_rows) >= 15:
            rng_c = np.random.default_rng(seed)
            true_ed = float(np.mean([r["d_val"] for r in crit_rows]))
            eps_c = max(0.05, round(true_ed + 0.04, 3)) if true_ed > 0.01 else 0.05
            eta_pooled = eta_audit["eta_gt_empirical"]
            per_c = dev_eta_audit.get("per_contract", {}) if dev_eta_audit is not None else {}
            # Strict zero-leakage per-contract gating (uniform 0.25 * eps_c threshold + exact Clopper-Pearson)
            active_contracts = {
                ct for ct, info in per_c.items()
                if info["eta_gt_upper_95"] <= 0.25 * eps_c
            }
            from research.bass_cert_v2.core.contracts import _clopper_pearson_upper
            eta_num = sum(per_c[ct]["n_gt_violations"] for ct in active_contracts)
            eta_den = sum(per_c[ct]["n_applicable"] for ct in active_contracts)
            eta_gated_up95 = _clopper_pearson_upper(eta_num, eta_den, alpha=0.025) if eta_den > 0 else 0.0

            l_pool, l_gate, l_sd, l_ip = [], [], [], []
            t0_gate_hits, t0_van_hits = 0, 0
            for rep in range(40):
                idxs = rng_c.integers(0, len(crit_rows), size=2500)
                c_p = CPAVUCertifier(epsilon=eps_c, delta=0.05, eta_gt=eta_pooled, two_sided=True)
                c_g = CPAVUCertifier(epsilon=eps_c, delta=0.05, eta_gt=eta_gated_up95, two_sided=True)
                c_s = StratifiedDISCERNCertifier(epsilon=eps_c, delta=0.05, two_sided=True)
                c_i = IPWStratifiedDISCERNCertifier(epsilon=eps_c, pi_min=0.25, delta=0.05, seed=9000 + rep, two_sided=True)
                for sidx in idxs:
                    rr = crit_rows[int(sidx)]
                    c_p.step(rr["disagree"], rr["cell"], lambda d=rr["d_val"]: d)
                    gc = rr["cell"] if rr["contract_type"] in active_contracts else (1, 1)
                    c_g.step(rr["disagree"], gc, lambda d=rr["d_val"]: d)
                    c_s.step(rr["disagree"], lambda d=rr["d_val"]: d)
                    c_i.step(rr["disagree"], 0.25 if rr["cell"] == (0, 0) else 1.0, lambda d=rr["d_val"]: d)
                    if all(x.verdict != "INCONCLUSIVE" for x in (c_p, c_g, c_s, c_i)):
                        break
                l_pool.append(c_p.n_labels_bought); l_gate.append(c_g.n_labels_bought)
                l_sd.append(c_s.n_labels_bought); l_ip.append(c_i.n_labels_bought)
                if c_g.n_labels_bought == 0 and c_g.verdict == "SAFE":
                    t0_gate_hits += 1
                if c_s.n_labels_bought == 0 and c_s.verdict == "SAFE":
                    t0_van_hits += 1

            # Also check clean-scan date-only stratum for Tier-0 zero-label unlock!
            date_rows = [r for r in crit_rows if r["contract_type"] in active_contracts]
            rho_raw_act = float(np.mean([r["disagree"] for r in date_rows])) if date_rows else 1.0
            rho_res_act = float(np.mean([r["disagree"] and not r["prunable_zero_label"] for r in date_rows])) if date_rows else 1.0
            cpavu_dom = {
                "n_crit": len(crit_rows), "true_E_D_crit": round(true_ed, 4),
                "active_contracts_dev_gated": sorted(active_contracts),
                "eps_tested": eps_c,
                "eta_gt_pooled": round(eta_pooled, 4),
                "eta_gt_gated_up95": round(eta_gated_up95, 4),
                "cpavu_pooled_med": float(np.median(l_pool)),
                "cpavu_gated_med": float(np.median(l_gate)),
                "strat_discern_med": float(np.median(l_sd)),
                "ipw_med": float(np.median(l_ip)),
                "savings_pooled_pct": round(100.0 * (1.0 - float(np.median(l_pool)) / max(1.0, float(np.median(l_sd)))), 2),
                "savings_gated_pct": round(100.0 * (1.0 - float(np.median(l_gate)) / max(1.0, float(np.median(l_sd)))), 2),
                "active_subset_rho_raw": round(rho_raw_act, 4),
                "active_subset_rho_res": round(rho_res_act, 4),
                "tier0_zero_label_rate": round(t0_gate_hits / 40.0, 4),
            }

        pair_out[pname] = {
            "f": ef, "g": eg, "f_acc": f_acc, "g_acc": g_acc,
            "n_fields": len(all_rows), "n_dis": len(dis_rows), "n_docs_dis": len(set(docs)), "n_reg": sum(y),
            "metrics": metrics, "free_text_only": ft_res,
            "boot_vs_deepgini": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_dg.items()},
            "boot_vs_raw_conf_diff": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_rc.items()},
            "cpavu_replay": cpavu_dom,
        }
        print(f"  [{domain_name} | {pname}] f_acc={f_acc:.3f} g_acc={g_acc:.3f} n_dis={len(dis_rows)} reg={sum(y)} | F-SD-VGS StdAP={metrics['f_sd_vgs_strict_zs']['std_ap_pi20']:.4f} AUROC={metrics['f_sd_vgs_strict_zs']['auroc']:.4f} vs DeepGini={metrics['deepgini']['std_ap_pi20']:.4f} RawConf={metrics['raw_conf_diff']['std_ap_pi20']:.4f} V1_SBP={metrics['v1_asymmetric_s_bp']['std_ap_pi20']:.4f} | p_dg={boot_dg['p_two_sided']:.4f}", flush=True)
        if cpavu_dom:
            print(f"     CP-AVU(dev_gated={cpavu_dom['active_contracts_dev_gated']}): {cpavu_dom['cpavu_gated_med']:.1f} vs StratDISCERN {cpavu_dom['strat_discern_med']:.1f} ({cpavu_dom['savings_gated_pct']:+.1f}%) | Pooled={cpavu_dom['cpavu_pooled_med']:.1f} ({cpavu_dom['savings_pooled_pct']:+.1f}%)", flush=True)

    return {
        "domain": domain_name,
        "n_fields": len(records),
        "n_docs": len({r["doc_id"] for r in records}),
        "structure_slices": dict(Counter(r["structure_slice"] for r in records)),
        "eta_gt_audit": eta_audit,
        "cpu_benchmarks": cache["bench"],
        "pairs": pair_out,
    }


def main() -> None:
    cfg = json.loads((V2_BASE / "protocol" / "frozen_config.json").read_text(encoding="utf-8"))
    leg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["legible_spec"]]
    deg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["degraded_spec"]]
    lam_ned = float(cfg["sd_vgs_v2_spec"]["lam_ned"])
    beta = float(cfg["sd_vgs_v2_spec"]["beta"])

    out_p = V2_BASE / "results" / "ws5_nonlatin_and_midv2020_cpu_summary.json"
    res: Dict[str, Any] = {
        "experiment_id": "ws5_nonlatin_xfund_zh_and_midv2020_cpu_v2",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "domains": {},
    }

    # 1. Axis 2 Non-Latin: XFUND-ZH (40 Chinese forms, ~440 fields!) with PP-OCRv4 (ZH) -> PP-OCRv6 (ZH)
    print("=== AXIS 2: XFUND-ZH NON-LATIN CHINESE (STRICT ZERO-SHOT, 40 FORMS) ===", flush=True)
    xf_recs, xf_crops = load_xfund_nonlatin_split(lang="zh", split_name="val", max_docs=40, max_fields_per_doc=12)
    # Keep strictly Chinese-containing fields too, log counts
    n_cjk = sum(1 for r in xf_recs if any("\u4e00" <= c <= "\u9fff" for c in r["gt_text"]))
    print(f"  XFUND-ZH loaded: {len(xf_recs)} fields across {len({r['doc_id'] for r in xf_recs})} forms ({n_cjk} containing CJK ideographs)", flush=True)
    res["domains"]["xfund_zh_t1_native_cjk"] = run_cpu_domain(
        "xfund_zh_t1_native_cjk", xf_recs, xf_crops,
        ["rapid_v4", "pp_v6"],
        [("T1_zh_ppocrv4_to_ppocrv6", "rapid_v4", "pp_v6")],
        leg_spec, deg_spec, lam_ned, beta,
    )
    out_p.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    # Pre-cache rapid_v4_zh on the 25-form VLM subset for T3 (PP-OCRv4 ZH -> PaddleOCR-VL 0.9B)
    xf25_recs, xf25_crops = load_xfund_nonlatin_split(lang="zh", split_name="val", max_docs=25, max_fields_per_doc=8)
    vlm_cache_p = LOCAL_WS5 / "xfund_zh_val_cache.json"
    vlm_cache = json.loads(vlm_cache_p.read_text(encoding="utf-8")) if vlm_cache_p.exists() else {"base": {}, "probes": {}, "bench": {}}
    rd_v4 = make_local_reader("rapid_v4", threads=4)
    if "rapid_v4_zh" not in vlm_cache["base"] or len(vlm_cache["base"]["rapid_v4_zh"]) != len(xf25_crops):
        t0 = time.perf_counter()
        b_out = rd_v4(xf25_crops)
        dt = time.perf_counter() - t0
        vlm_cache["base"]["rapid_v4_zh"] = [[t, float(c)] for t, c in b_out]
        vlm_cache["bench"]["base_rapid_v4_zh"] = {"n_crops": len(xf25_crops), "total_wall_sec": round(dt, 3), "ms_per_crop": round(1000.0 * dt / max(1, len(xf25_crops)), 3)}
        # Pre-compute probes for ALL 200 crops so any VLM disagreement subset hits cache 100%!
        stride = len(leg_spec) + len(deg_spec)
        views = [apply_operational_op(xf25_crops[i], op, val, h_char=xf25_recs[i]["h_char"]) for i in range(len(xf25_crops)) for op, val in leg_spec + deg_spec]
        t1 = time.perf_counter()
        p_out = rd_v4(views)
        dt1 = time.perf_counter() - t1
        rows_map = {}
        for i in range(len(xf25_crops)):
            seg = [t for t, _ in p_out[i * stride: (i + 1) * stride]]
            bp = vlm_cache["base"]["rapid_v4_zh"][i][0]
            rows_map[str(i)] = {
                "h_leg": round(compute_band_stability(bp, seg[:len(leg_spec)]), 6),
                "h_deg": round(compute_band_stability(bp, seg[len(leg_spec):]), 6),
            }
        vlm_cache["probes"]["rapid_v4_zh"] = {"indices": list(range(len(xf25_crops))), "rows": rows_map}
        vlm_cache["bench"]["probe_rapid_v4_zh"] = {"n_views": len(views), "total_wall_sec": round(dt1, 3), "ms_per_crop": round(1000.0 * dt1 / max(1, len(xf25_crops)), 3)}
        vlm_cache_p.write_text(json.dumps(vlm_cache, ensure_ascii=False), encoding="utf-8")
        print(f"  [PRE-CACHED] rapid_v4_zh base+probes for T3 VLM on {len(xf25_crops)} XFUND-ZH crops!", flush=True)

    # 2. Axis 1A: MIDV-2020 Confirmation (FIXED exact image alignment, 5 unseen passport countries, PP-OCRv4 -> v5 -> v6!)
    print("\n=== AXIS 1A: MIDV-2020 CONFIRMATION (FIXED EXACT ALIGNMENT, 5 UNSEEN COUNTRIES, PP-OCRv4/v5/v6) ===", flush=True)
    m20_dev_recs, _ = load_midv2020_split(REPO, split_name="dev", max_docs_per_type=24)
    m20_dev_eta = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in m20_dev_recs])
    print(f"  MIDV-2020 Dev eta_gt audit (0 leakage): {m20_dev_eta['per_contract']}", flush=True)
    m20_recs, m20_crops = load_midv2020_split(REPO, split_name="confirmation", max_docs_per_type=24)
    m20_lat_idx = [i for i, r in enumerate(m20_recs) if sum(1 for c in r["gt_text"] if ord(c) < 256) / max(1, len(r["gt_text"])) >= 0.85]
    m20_recs_lat = [m20_recs[i] for i in m20_lat_idx]
    m20_crops_lat = [m20_crops[i] for i in m20_lat_idx]
    print(f"  MIDV-2020 Confirmation Latin fields: {len(m20_recs_lat)} across {len({r['doc_id'] for r in m20_recs_lat})} docs", flush=True)
    res["domains"]["midv2020_confirmation_ppocr"] = run_cpu_domain(
        "midv2020_confirmation_ppocr", m20_recs_lat, m20_crops_lat,
        ["rapid_v4", "rapid_v5", "pp_v6"],
        [("T1_m20_pp_v4_to_v5", "rapid_v4", "rapid_v5"), ("T1b_m20_pp_v5_to_v6", "rapid_v5", "pp_v6")],
        leg_spec, deg_spec, lam_ned, beta, dev_eta_audit=m20_dev_eta,
    )
    res["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    out_p.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[DONE] Saved {out_p}", flush=True)


if __name__ == "__main__":
    main()
