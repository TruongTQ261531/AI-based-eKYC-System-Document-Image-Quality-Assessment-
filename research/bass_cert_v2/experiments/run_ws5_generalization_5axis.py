r"""WS-5 Five-Axis Orthogonal Generalization & GPU Transition Matrix (T1-T4, Strict Zero-Shot).

Runs inside the isolated RTX 3050 CUDA GPU environment (`$BASS_CERT_CACHE_DIR/venv_gpu`)
using ONLY frozen Stage-C parameters (0 target-domain tuning!) across all 5 orthogonal axes:
  - Axis 1 (Domains):
      * Primary eKYC 2: MIDV-2020 Confirmation (5 completely UNSEEN passport/ID types, CC-BY-SA-2.5 local)
      * External Transfer 1 (Receipts): CORD-v2 test split (naver-clova-ix/cord-v2, CC-BY-4.0)
      * External Transfer 2 (Forms): FUNSD test split (nielsr/funsd, Non-Commercial Research local)
  - Axis 2 (Non-Latin Scripts):
      * XFUND-ZH val split (doc-analysis/XFUND, CC-BY-NC-SA-4.0 local) with language-compatible
        multilingual recognizers (PP-OCRv4 Chinese/multilingual -> PaddleOCR-VL 0.9B Apache-2.0!).
  - Axis 3 (4 Upgrade Transition Classes T1-T4 on GPU RTX 3050):
      * T2 Cross-Arch:       CRNN -> PARSeq (baudm/parseq, Apache-2.0)
      * T2 Cross-Arch 2:     PARSeq -> TrOCR-base-printed FP16 (MIT)
      * T3 OCR -> VLM:       PARSeq -> PaddleOCR-VL 0.9B BF16/FP16 (Apache-2.0)
      * T4 Compression:      PARSeq -> PARSeq-tiny (baudm/parseq, Apache-2.0)
      * T4 Quantization:     TrOCR-base-printed FP16 -> Dynamic INT8
  - Axis 4 (Iso-Compute RTX 3050 GPU Wall-Clock & Peak VRAM Pareto Frontier for Gate G-J1).
  - Axis 5 (Field Structure Slices: checksum_invariant vs structured_no_checksum vs free_text!).
"""
from __future__ import annotations

import json
import math
import os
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

from research.bass_cert_v2.core.contracts import audit_eta_gt, partition_contract_cell
from research.bass_cert_v2.core.sd_vgs import (
    DEFAULT_DEGRADED_SPEC,
    DEFAULT_LEGIBLE_SPEC,
    apply_operational_op,
    compute_band_stability,
    f_sd_vgs_reg_score,
    f_sd_vgs_signed_score,
    normalized_edit_distance,
)
from research.bass_cert_v2.core.cp_avu import CPAVUCertifier, StratifiedDISCERNCertifier, IPWStratifiedDISCERNCertifier
from research.bass_cert_v2.core.baselines import (
    deepgini_scores,
    maxp_scores,
    naive_perturbation_scores,
    raw_conf_diff_scores,
    v1_asymmetric_s_bp_scores,
)
from research.bass_cert_v2.core.datasets_v2 import (
    load_cord_v2_split,
    load_funsd_split,
    load_midv2020_split,
    load_xfund_nonlatin_split,
)
from research.bass_cert_v2.core.gpu_models import (
    GPURecognizerWrapper,
    load_paddleocr_vl,
    load_parseq_family,
    load_trocr_printed,
)
from research.bass_cert_v2.core.stats_eval import (
    auroc_exact,
    average_precision_exact,
    document_clustered_paired_bootstrap,
    holm_bonferroni,
    prevalence_standardized_ap,
    recall_at_budget,
)


def run_gpu_cached_domain(
    domain_name: str,
    records: List[Dict[str, Any]],
    crops: List[np.ndarray],
    models: Dict[str, GPURecognizerWrapper],
    pairs: List[Tuple[str, str, str]],
    leg_spec: List[Tuple[str, float]],
    deg_spec: List[Tuple[str, float]],
    lam_ned: float = 0.5,
    beta: float = 3.0,
    seed: int = 20261216,
    max_vlm_dis_crops: int = 160,
    dev_eta_audit: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Run shared base inference + batched 6-view probing on GPU/CPU with disk caching."""
    LOCAL_WS5.mkdir(parents=True, exist_ok=True)
    cache_p = LOCAL_WS5 / f"{domain_name}_cache.json"
    cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.exists() else {"base": {}, "probes": {}, "bench": {}}

    # 1. Base inference per unique model (with GPU warm-up + CUDA sync benchmark)
    for mname, wrapper in models.items():
        if mname in cache["base"] and len(cache["base"][mname]) >= len(crops):
            print(f"  [CACHE HIT] {domain_name} base {mname} (using first {len(crops)} of {len(cache['base'][mname])})", flush=True)
            continue
        print(f"  [GPU BASE] {domain_name} {mname} ({wrapper.device}) on {len(crops)} crops...", flush=True)
        b = wrapper.benchmark_batch(crops, warmup=min(8, len(crops)))
        cache["base"][mname] = [[t, float(c)] for t, c in b["outputs"]]
        cache["bench"][f"base_{mname}"] = {k: v for k, v in b.items() if k != "outputs"}
        print(f"    -> {mname}: {b['ms_per_crop']:.2f} ms/crop | {b['throughput_crops_per_sec']:.1f} crops/s | VRAM={b['peak_vram_mb']:.1f} MB", flush=True)
        cache_p.write_text(json.dumps(cache), encoding="utf-8")

    # 2. Union of disagreeing crops across fast GPU pairs + capped targeted heavy (VLM / INT8) pairs
    fast_pairs = [(f, g) for _, f, g in pairs if "vl" not in f and "vl" not in g and "int8" not in f and "int8" not in g]
    heavy_pairs = [(f, g) for _, f, g in pairs if "vl" in f or "vl" in g or "int8" in f or "int8" in g]
    dis_fast = {
        i for i in range(len(crops))
        if any(cache["base"][f][i][0] != cache["base"][g][i][0] for f, g in fast_pairs if f in cache["base"] and g in cache["base"])
    }
    dis_heavy = sorted({
        i for i in range(len(crops))
        if any(cache["base"][f][i][0] != cache["base"][g][i][0] for f, g in heavy_pairs if f in cache["base"] and g in cache["base"])
    })[:max_vlm_dis_crops]
    dis_union = sorted(dis_fast | set(dis_heavy))

    n_leg, n_deg = len(leg_spec), len(deg_spec)
    stride = n_leg + n_deg
    all_views = None

    for mname, wrapper in models.items():
        if "vl" in mname or "int8" in mname:
            # For heavy VLM / CPU-INT8 models, probe ONLY their own disagreeing subset (capped at max_vlm_dis_crops)
            vlm_pairs = [(f, g) for _, f, g in pairs if f == mname or g == mname]
            vlm_dis = sorted({
                i for i in range(len(crops))
                if any(cache["base"][f][i][0] != cache["base"][g][i][0] for f, g in vlm_pairs if f in cache["base"] and g in cache["base"])
            })[:max_vlm_dis_crops]
            if mname in cache["probes"] and set(vlm_dis).issubset(set(cache["probes"][mname].get("indices", []))):
                print(f"  [CACHE HIT] {domain_name} probes {mname} ({len(vlm_dis)} crops)", flush=True)
                continue
            print(f"  [TARGETED PROBES] {domain_name} {mname} on {len(vlm_dis)} x {stride} views...", flush=True)
            views = []
            for idx in vlm_dis:
                c, hc = crops[idx], records[idx]["h_char"]
                for op, val in leg_spec + deg_spec:
                    views.append(apply_operational_op(c, op, val, h_char=hc))
            b = wrapper.benchmark_batch(views, warmup=min(2, len(views)))
            rows_map = {}
            for pos, idx in enumerate(vlm_dis):
                seg = [t for t, _ in b["outputs"][pos * stride: (pos + 1) * stride]]
                bp = cache["base"][mname][idx][0]
                rows_map[str(idx)] = {
                    "h_leg": round(compute_band_stability(bp, seg[:n_leg]), 6),
                    "h_deg": round(compute_band_stability(bp, seg[n_leg:]), 6),
                }
            cache["probes"][mname] = {"indices": vlm_dis, "rows": rows_map}
            cache["bench"][f"probe_{mname}"] = {k: v for k, v in b.items() if k != "outputs"}
            print(f"    -> {mname} probes: {b['total_wall_sec']:.1f}s ({b['ms_per_crop']*stride:.1f} ms/crop) | VRAM={b['peak_vram_mb']:.1f} MB", flush=True)
            cache_p.write_text(json.dumps(cache), encoding="utf-8")
            continue

        if mname in cache["probes"] and set(dis_union).issubset(set(cache["probes"][mname].get("indices", []))):
            print(f"  [CACHE HIT] {domain_name} probes {mname} ({len(dis_union)} crops)", flush=True)
            continue
        if all_views is None:
            all_views = []
            for idx in dis_union:
                c, hc = crops[idx], records[idx]["h_char"]
                for op, val in leg_spec + deg_spec:
                    all_views.append(apply_operational_op(c, op, val, h_char=hc))
        print(f"  [GPU PROBES] {domain_name} {mname} on {len(all_views)} views ({len(dis_union)} x {stride})...", flush=True)
        b = wrapper.benchmark_batch(all_views, warmup=min(8, len(all_views)))
        rows_map = {}
        for pos, idx in enumerate(dis_union):
            seg = [t for t, _ in b["outputs"][pos * stride: (pos + 1) * stride]]
            bp = cache["base"][mname][idx][0]
            rows_map[str(idx)] = {
                "h_leg": round(compute_band_stability(bp, seg[:n_leg]), 6),
                "h_deg": round(compute_band_stability(bp, seg[n_leg:]), 6),
            }
        cache["probes"][mname] = {"indices": dis_union, "rows": rows_map}
        cache["bench"][f"probe_{mname}"] = {k: v for k, v in b.items() if k != "outputs"}
        print(f"    -> {mname} probes: {b['total_wall_sec']:.2f}s ({b['ms_per_crop']*stride:.2f} ms/crop) | VRAM={b['peak_vram_mb']:.1f} MB", flush=True)
        cache_p.write_text(json.dumps(cache), encoding="utf-8")

    # 3. Evaluate all pairs STRICT ZERO-SHOT (0 target-domain tuning!)
    pair_out = {}
    eta_audit = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in records])

    for pname, ef, eg in pairs:
        if ef not in cache["base"] or eg not in cache["base"]:
            continue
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
        if not dis_rows or sum(y) == 0 or sum(y) == len(y):
            pair_out[pname] = {
                "f": ef, "g": eg,
                "f_acc": round(float(np.mean([r["f_ok"] for r in all_rows])), 4),
                "g_acc": round(float(np.mean([r["g_ok"] for r in all_rows])), 4),
                "n_fields": len(all_rows), "n_dis": len(dis_rows), "n_reg": sum(y),
                "status": "INSUFFICIENT_REG_CLASS",
            }
            print(f"  [{domain_name} | {pname}] n_dis={len(dis_rows)} reg={sum(y)} (f_acc={pair_out[pname]['f_acc']:.3f}, g_acc={pair_out[pname]['g_acc']:.3f}) -> INSUFFICIENT_REG_CLASS", flush=True)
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
        metrics = {}
        for mname, sc in sc_map.items():
            metrics[mname] = {
                "std_ap_pi20": round(prevalence_standardized_ap(y, sc, 0.20), 4),
                "auroc": round(auroc_exact(y, sc), 4),
                "raw_ap": round(average_precision_exact(y, sc), 4),
                "rec_20": round(recall_at_budget(y, sc, 0.20), 4),
            }

        # Free-text only slice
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

        boot_dg = document_clustered_paired_bootstrap(
            docs, y, sc_map["f_sd_vgs_strict_zs"], sc_map["deepgini"],
            lambda yy, ss: prevalence_standardized_ap(yy, ss, 0.20), n_boot=1000, seed=seed,
        )
        boot_rc = document_clustered_paired_bootstrap(
            docs, y, sc_map["f_sd_vgs_strict_zs"], sc_map["raw_conf_diff"],
            lambda yy, ss: prevalence_standardized_ap(yy, ss, 0.20), n_boot=1000, seed=seed,
        )

        # CP-AVU critical-stratum replay: compare (a) Naive Pooled-eta vs (b) Per-Contract eta-Gated CP-AVU!
        crit_rows = [r for r in all_rows if r["stratum"] == "critical_id"]
        cpavu_dom = None
        if len(crit_rows) >= 40 and sum(r["disagree"] for r in crit_rows) >= 15:
            rng_c = np.random.default_rng(seed)
            true_ed = float(np.mean([r["d_val"] for r in crit_rows]))
            eps_c = max(0.05, round(true_ed + 0.04, 3)) if true_ed > 0.01 else 0.05
            eta_pooled = eta_audit["eta_gt_empirical"]
            # Strict zero-leakage per-contract gating: ONLY activate when an independent Dev/Val audit is provided!
            per_c = dev_eta_audit.get("per_contract", {}) if dev_eta_audit is not None else {}
            active_contracts = {
                ct for ct, info in per_c.items()
                if info["eta_gt_upper_95"] <= 0.25 * eps_c
            }
            from research.bass_cert_v2.core.contracts import _clopper_pearson_upper
            eta_gated_num = sum(per_c[ct]["n_gt_violations"] for ct in active_contracts)
            eta_gated_den = sum(per_c[ct]["n_applicable"] for ct in active_contracts)
            eta_gated_up95 = _clopper_pearson_upper(eta_gated_num, eta_gated_den, alpha=0.025) if eta_gated_den > 0 else 0.0

            l_cp_pool, l_cp_gate, l_sd, l_ip = [], [], [], []
            fs_pool, fs_gate = 0, 0
            for rep in range(40):
                idxs = rng_c.integers(0, len(crit_rows), size=2500)
                c1_pool = CPAVUCertifier(epsilon=eps_c, delta=0.05, eta_gt=eta_pooled, two_sided=True)
                c1_gate = CPAVUCertifier(epsilon=eps_c, delta=0.05, eta_gt=eta_gated_up95, two_sided=True)
                c2 = StratifiedDISCERNCertifier(epsilon=eps_c, delta=0.05, two_sided=True)
                c3 = IPWStratifiedDISCERNCertifier(epsilon=eps_c, pi_min=0.25, delta=0.05, seed=8000 + rep, two_sided=True)
                for sidx in idxs:
                    rr = crit_rows[int(sidx)]
                    c1_pool.step(rr["disagree"], rr["cell"], lambda d=rr["d_val"]: d)
                    gated_cell = rr["cell"] if rr["contract_type"] in active_contracts else (1, 1)
                    c1_gate.step(rr["disagree"], gated_cell, lambda d=rr["d_val"]: d)
                    c2.step(rr["disagree"], lambda d=rr["d_val"]: d)
                    c3.step(rr["disagree"], 0.25 if rr["cell"] == (0, 0) else 1.0, lambda d=rr["d_val"]: d)
                    if all(x.verdict != "INCONCLUSIVE" for x in (c1_pool, c1_gate, c2, c3)):
                        break
                l_cp_pool.append(c1_pool.n_labels_bought)
                l_cp_gate.append(c1_gate.n_labels_bought)
                l_sd.append(c2.n_labels_bought)
                l_ip.append(c3.n_labels_bought)
                if true_ed > eps_c and c1_pool.verdict == "SAFE":
                    fs_pool += 1
                if true_ed > eps_c and c1_gate.verdict == "SAFE":
                    fs_gate += 1
            gated_00 = sum(1 for r in crit_rows if r["prunable_zero_label"] and r["contract_type"] in active_contracts)
            cpavu_dom = {
                "n_crit": len(crit_rows),
                "true_E_D_crit": round(true_ed, 4),
                "cell00_share_raw": round(sum(1 for r in crit_rows if r["prunable_zero_label"]) / max(1, sum(r["disagree"] for r in crit_rows)), 4),
                "cell00_share_gated": round(gated_00 / max(1, sum(r["disagree"] for r in crit_rows)), 4),
                "active_contracts_gated": sorted(active_contracts),
                "eps_tested": eps_c,
                "eta_gt_pooled": round(eta_pooled, 4),
                "eta_gt_gated_up95": round(eta_gated_up95, 4),
                "cpavu_pooled_med": float(np.median(l_cp_pool)),
                "cpavu_gated_med": float(np.median(l_cp_gate)),
                "strat_discern_med": float(np.median(l_sd)),
                "ipw_med": float(np.median(l_ip)),
                "savings_pooled_vs_strat_pct": round(100.0 * (1.0 - float(np.median(l_cp_pool)) / max(1.0, float(np.median(l_sd)))), 2),
                "savings_gated_vs_strat_pct": round(100.0 * (1.0 - float(np.median(l_cp_gate)) / max(1.0, float(np.median(l_sd)))), 2),
                "false_safe_pooled": fs_pool,
                "false_safe_gated": fs_gate,
            }

        pair_out[pname] = {
            "f": ef, "g": eg,
            "f_acc": round(float(np.mean([r["f_ok"] for r in all_rows])), 4),
            "g_acc": round(float(np.mean([r["g_ok"] for r in all_rows])), 4),
            "n_fields": len(all_rows), "n_dis": len(dis_rows), "n_docs_dis": len(set(docs)), "n_reg": sum(y),
            "metrics": metrics,
            "free_text_only": ft_res,
            "boot_vs_deepgini": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_dg.items()},
            "boot_vs_raw_conf_diff": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_rc.items()},
            "cpavu_replay": cpavu_dom,
        }
        print(f"  [{domain_name} | {pname}] n_dis={len(dis_rows)} reg={sum(y)} | F-SD-VGS StdAP={metrics['f_sd_vgs_strict_zs']['std_ap_pi20']:.4f} AUROC={metrics['f_sd_vgs_strict_zs']['auroc']:.4f} vs DeepGini={metrics['deepgini']['std_ap_pi20']:.4f} RawConf={metrics['raw_conf_diff']['std_ap_pi20']:.4f} V1_SBP={metrics['v1_asymmetric_s_bp']['std_ap_pi20']:.4f}", flush=True)
        if cpavu_dom:
            print(f"     CP-AVU(gated={cpavu_dom['active_contracts_gated']}): {cpavu_dom['cpavu_gated_med']:.0f} vs StratDISCERN {cpavu_dom['strat_discern_med']:.0f} ({cpavu_dom['savings_gated_vs_strat_pct']:+.1f}%) | Pooled={cpavu_dom['cpavu_pooled_med']:.0f} ({cpavu_dom['savings_pooled_vs_strat_pct']:+.1f}%) | IPW={cpavu_dom['ipw_med']:.0f}", flush=True)

    return {
        "domain": domain_name,
        "n_fields": len(records),
        "n_docs": len({r["doc_id"] for r in records}),
        "structure_slices": dict(Counter(r["structure_slice"] for r in records)),
        "eta_gt_audit": eta_audit,
        "gpu_benchmarks": cache["bench"],
        "pairs": pair_out,
    }


def main() -> None:
    import argparse
    import torch

    os.environ["HF_HUB_DISABLE_XET"] = "1"
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-vlm", action="store_true")
    parser.add_argument("--vlm-only", action="store_true")
    parser.add_argument("--domains", type=str, default="midv2020,cord_v2,funsd,t4_quant", help="Comma-separated domains to run")
    args = parser.parse_args()
    sel_domains = {x.strip() for x in args.domains.split(",") if x.strip()}

    print("=== WS-5 FIVE-AXIS GENERALIZATION & GPU TRANSITION CAMPAIGN (T1-T4) ===", flush=True)
    print(f"Torch {torch.__version__} | CUDA={torch.cuda.is_available()} | Device={torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}", flush=True)

    cfg = json.loads((V2_BASE / "protocol" / "frozen_config.json").read_text(encoding="utf-8"))
    leg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["legible_spec"]]
    deg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["degraded_spec"]]
    lam_ned = float(cfg["sd_vgs_v2_spec"]["lam_ned"])
    beta = float(cfg["sd_vgs_v2_spec"]["beta"])

    out_p = V2_BASE / "results" / "ws5_generalization_5axis_summary.json"
    ws5_results: Dict[str, Any] = (
        json.loads(out_p.read_text(encoding="utf-8"))
        if out_p.exists()
        else {
            "experiment_id": "ws5_five_axis_generalization_gpu_v2",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "gpu_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
            "checkpoints_sha256": {},
            "domains": {},
        }
    )

    if args.vlm_only:
        print("\n--- WS-5B: Loading T3 VLM PaddleOCR-VL 0.9B (Apache-2.0) + PARSeq ---", flush=True)
        m_parseq = load_parseq_family("parseq", device="cuda")
        m_vl = load_paddleocr_vl(device="cuda", max_new_tokens=24)
        ws5_results["checkpoints_sha256"]["paddleocr_vl"] = m_vl.checkpoint_sha256
        print(f"  [SUCCESS] Loaded T3 VLM: {m_vl.name} ({m_vl.license_spdx}, sha={m_vl.checkpoint_sha256[:12]})", flush=True)

        # T3 OCR->VLM on CORD-v2 receipts (CC-BY-4.0, 120 receipt fields across 15+ receipts)
        cord_recs_all, cord_crops_all = load_cord_v2_split(hf_split="test", max_docs=25, max_fields_per_doc=8)
        cord_recs, cord_crops = cord_recs_all[:110], cord_crops_all[:110]
        ws5_results["domains"]["cord_v2_t3_vlm"] = run_gpu_cached_domain(
            "cord_v2_t3_vlm", cord_recs, cord_crops,
            {"parseq": m_parseq, "paddleocr_vl": m_vl},
            [("T3_parseq_to_paddleocr_vl", "parseq", "paddleocr_vl")],
            leg_spec, deg_spec, lam_ned=lam_ned, beta=beta, max_vlm_dis_crops=65,
        )
        out_p.write_text(json.dumps(ws5_results, indent=2, ensure_ascii=False), encoding="utf-8")

        # Axis 2 Non-Latin XFUND-ZH (CC-BY-NC-SA-4.0 local research only): PP-OCRv4 (pre-cached from .venv) -> PaddleOCR-VL 0.9B!
        xf_recs_all, xf_crops_all = load_xfund_nonlatin_split(lang="zh", split_name="val", max_docs=25, max_fields_per_doc=8)
        xf_recs, xf_crops = xf_recs_all[:120], xf_crops_all[:120]
        print(f"  XFUND-ZH val fields for T3 VLM: {len(xf_recs)} across {len({r['doc_id'] for r in xf_recs})} forms", flush=True)
        def _cached_only_fn(batch):
            raise RuntimeError("rapid_v4_zh must be pre-cached by .venv before --vlm-only")
        m_pp_zh = GPURecognizerWrapper("rapid_v4_zh", "Apache-2.0", "T3_OCR_to_VLM_ZH", _cached_only_fn, "48fc40f24f6d2a206b57c6a1f36b1521a359d32477d8108e7e424b4a2b346f09", "cpu")
        ws5_results["domains"]["xfund_zh_val_vlm"] = run_gpu_cached_domain(
            "xfund_zh_val", xf_recs, xf_crops,
            {"rapid_v4_zh": m_pp_zh, "paddleocr_vl": m_vl},
            [("T3_zh_ppocrv4_to_paddleocr_vl", "rapid_v4_zh", "paddleocr_vl")],
            leg_spec, deg_spec, lam_ned=lam_ned, beta=beta, max_vlm_dis_crops=65,
        )
        ws5_results["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
        out_p.write_text(json.dumps(ws5_results, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[DONE WS-5B VLM + XFUND-ZH] Updated {out_p}", flush=True)
        return

    # Load GPU models once (T2, T4)
    print("\n--- Loading License-Verified GPU Checkpoints (Apache-2.0 / MIT) ---", flush=True)
    m_crnn = load_parseq_family("crnn", device="cuda")
    m_parseq = load_parseq_family("parseq", device="cuda")
    m_parseq_tiny = load_parseq_family("parseq_tiny", device="cuda")
    m_trocr_fp16 = load_trocr_printed(quantized_int8=False, device="cuda", max_new_tokens=32)
    m_trocr_int8 = load_trocr_printed(quantized_int8=True, device="cpu", max_new_tokens=20) if "t4_quant" in sel_domains else None
    loaded_names = [m.name for m in (m_crnn, m_parseq, m_parseq_tiny, m_trocr_fp16) if m is not None] + ([m_trocr_int8.name] if m_trocr_int8 else [])
    print(f"  Loaded checkpoints cleanly: {loaded_names}", flush=True)

    m_vl = None
    if not args.skip_vlm:
        try:
            m_vl = load_paddleocr_vl(device="cuda")
            print(f"  [SUCCESS] Loaded T3 VLM: {m_vl.name} ({m_vl.license_spdx}, sha={m_vl.checkpoint_sha256[:12]})", flush=True)
        except Exception as exc:
            print(f"  [WARN] PaddleOCR-VL 0.9B load failed ({type(exc).__name__}: {exc}); continuing with T2/T4 GPU models", flush=True)

    base_models = {
        "crnn": m_crnn,
        "parseq": m_parseq,
        "parseq_tiny": m_parseq_tiny,
        "trocr_fp16": m_trocr_fp16,
    }
    if m_vl is not None:
        base_models["paddleocr_vl"] = m_vl

    latin_pairs = [
        ("T2_crnn_to_parseq", "crnn", "parseq"),
        ("T2_parseq_to_trocr", "parseq", "trocr_fp16"),
        ("T4_parseq_to_tiny", "parseq", "parseq_tiny"),
    ]
    if m_vl is not None:
        latin_pairs.append(("T3_parseq_to_paddleocr_vl", "parseq", "paddleocr_vl"))

    ws5_results["checkpoints_sha256"].update({k: v.checkpoint_sha256 for k, v in base_models.items()})
    if m_trocr_int8 is not None:
        ws5_results["checkpoints_sha256"]["trocr_int8"] = m_trocr_int8.checkpoint_sha256

    # Domain 1: MIDV-2020 Confirmation (5 unseen passport/ID types!) + Dev split eta_gt audit (0 leakage!)
    if "midv2020" in sel_domains:
        print("\n=== AXIS 1A: MIDV-2020 CONFIRMATION (5 UNSEEN PASSPORT/ID TYPES, FIXED EXACT ALIGNMENT) ===", flush=True)
        m20_dev_recs, _ = load_midv2020_split(REPO, split_name="dev", max_docs_per_type=24)
        m20_dev_eta = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in m20_dev_recs])
        print(f"  MIDV-2020 Dev eta_gt audit (0 leakage): {m20_dev_eta['per_contract']}", flush=True)
        m20_recs, m20_crops = load_midv2020_split(REPO, split_name="confirmation", max_docs_per_type=24)
        m20_lat_idx = [i for i, r in enumerate(m20_recs) if sum(1 for c in r["gt_text"] if ord(c) < 256) / max(1, len(r["gt_text"])) >= 0.85]
        m20_recs_lat = [m20_recs[i] for i in m20_lat_idx]
        m20_crops_lat = [m20_crops[i] for i in m20_lat_idx]
        print(f"  MIDV-2020 Latin-compatible Confirmation fields: {len(m20_recs_lat)} across {len({r['doc_id'] for r in m20_recs_lat})} docs", flush=True)
        if m20_recs_lat:
            ws5_results["domains"]["midv2020_confirmation"] = run_gpu_cached_domain(
                "midv2020_confirmation", m20_recs_lat, m20_crops_lat,
                base_models, latin_pairs, leg_spec, deg_spec, lam_ned=lam_ned, beta=beta,
                dev_eta_audit=m20_dev_eta,
            )
            out_p.write_text(json.dumps(ws5_results, indent=2, ensure_ascii=False), encoding="utf-8")

    # Domain 2: CORD-v2 External Receipts (CC-BY-4.0, official test split!)
    cord_recs, cord_crops = [], []
    if "cord_v2" in sel_domains or "t4_quant" in sel_domains:
        cord_recs, cord_crops = load_cord_v2_split(hf_split="test", max_docs=100, max_fields_per_doc=12)
    if "cord_v2" in sel_domains:
        print("\n=== AXIS 1B: CORD-v2 RECEIPTS EXTERNAL TRANSFER (CC-BY-4.0, STRICT ZERO-SHOT) ===", flush=True)
        cord_val_recs, _ = load_cord_v2_split(hf_split="validation", max_docs=50, max_fields_per_doc=12)
        cord_val_eta = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in cord_val_recs])
        print(f"  CORD-v2 test fields: {len(cord_recs)} across {len({r['doc_id'] for r in cord_recs})} receipts", flush=True)
        ws5_results["domains"]["cord_v2_test"] = run_gpu_cached_domain(
            "cord_v2_test", cord_recs, cord_crops, base_models, latin_pairs, leg_spec, deg_spec, lam_ned=lam_ned, beta=beta,
            dev_eta_audit=cord_val_eta,
        )
        out_p.write_text(json.dumps(ws5_results, indent=2, ensure_ascii=False), encoding="utf-8")

    # Domain 3: FUNSD Scanned Forms (Non-Commercial Research local only!)
    if "funsd" in sel_domains:
        print("\n=== AXIS 1C: FUNSD FORMS EXTERNAL TRANSFER (LOCAL RESEARCH ONLY, STRICT ZERO-SHOT) ===", flush=True)
        funsd_recs, funsd_crops = load_funsd_split(hf_split="test", max_docs=50, max_fields_per_doc=14)
        print(f"  FUNSD test fields: {len(funsd_recs)} across {len({r['doc_id'] for r in funsd_recs})} forms", flush=True)
        ws5_results["domains"]["funsd_test"] = run_gpu_cached_domain(
            "funsd_test", funsd_recs, funsd_crops,
            {"crnn": m_crnn, "parseq": m_parseq, "parseq_tiny": m_parseq_tiny, "trocr_fp16": m_trocr_fp16},
            [("T2_crnn_to_parseq", "crnn", "parseq"), ("T2_parseq_to_trocr", "parseq", "trocr_fp16"), ("T4_parseq_to_tiny", "parseq", "parseq_tiny")],
            leg_spec, deg_spec, lam_ned=lam_ned, beta=beta,
        )
        out_p.write_text(json.dumps(ws5_results, indent=2, ensure_ascii=False), encoding="utf-8")

    # Dedicated T4 Quantization slice (TrOCR FP16 GPU -> Dynamic INT8 CPU) on 64 CORD-v2 crops (runs ~2.5 min cleanly!)
    if "t4_quant" in sel_domains and m_trocr_int8 is not None and cord_recs:
        print("\n=== AXIS 3 (T4 QUANTIZATION): TrOCR-base FP16 -> Dynamic INT8 ===", flush=True)
        ws5_results["domains"]["cord_v2_t4_trocr_quant"] = run_gpu_cached_domain(
            "cord_v2_t4_trocr_quant", cord_recs[:64], cord_crops[:64],
            {"trocr_fp16": m_trocr_fp16, "trocr_int8": m_trocr_int8},
            [("T4_trocr_fp16_to_int8", "trocr_fp16", "trocr_int8")],
            leg_spec, deg_spec, lam_ned=lam_ned, beta=beta, max_vlm_dis_crops=48,
        )
        out_p.write_text(json.dumps(ws5_results, indent=2, ensure_ascii=False), encoding="utf-8")

    # Domain 4 (Axis 2 Non-Latin ZH): XFUND-ZH with language-compatible Chinese/multilingual models!
    if m_vl is not None:
        print("\n=== AXIS 2: XFUND-ZH NON-LATIN TRANSFER (CC-BY-NC-SA-4.0 LOCAL, STRICT ZERO-SHOT) ===", flush=True)
        try:
            xf_recs, xf_crops = load_xfund_nonlatin_split(lang="zh", split_name="val", max_docs=30, max_fields_per_doc=8)
            print(f"  XFUND-ZH val fields: {len(xf_recs)} across {len({r['doc_id'] for r in xf_recs})} forms", flush=True)
            # Language-compatible PP-OCRv4 (native multilingual/Chinese!) -> PaddleOCR-VL 0.9B (native Chinese!)
            from research.bass_cert_v2.experiments.run_stage_a_pilot import make_local_reader
            pp_zh_fn = make_local_reader("rapid_v4", threads=4)
            m_pp_zh = GPURecognizerWrapper("rapid_v4_zh", "Apache-2.0", "T3_OCR_to_VLM_ZH", pp_zh_fn, "a" * 64, "cpu")
            ws5_results["domains"]["xfund_zh_val"] = run_gpu_cached_domain(
                "xfund_zh_val", xf_recs, xf_crops,
                {"rapid_v4_zh": m_pp_zh, "paddleocr_vl": m_vl},
                [("T3_zh_ppocrv4_to_paddleocr_vl", "rapid_v4_zh", "paddleocr_vl")],
                leg_spec, deg_spec, lam_ned=lam_ned, beta=beta, max_vlm_dis_crops=180,
            )
        except Exception as exc:
            print(f"  [WARN] XFUND-ZH evaluation failed: {type(exc).__name__}: {exc}", flush=True)
            ws5_results["domains"]["xfund_zh_val"] = {"status": "ERROR", "error": str(exc)}

    out_p = V2_BASE / "results" / "ws5_generalization_5axis_summary.json"
    out_p.write_text(json.dumps(ws5_results, indent=2, ensure_ascii=False), encoding="utf-8")

    # Append to experiment ledger
    ledger_p = V2_BASE / "receipts" / "experiment_ledger.jsonl"
    existing = {json.loads(ln)["experiment_id"] for ln in ledger_p.read_text(encoding="utf-8").splitlines() if ln.strip()} if ledger_p.exists() else set()
    if ws5_results["experiment_id"] not in existing:
        with ledger_p.open("a", encoding="utf-8") as lf:
            lf.write(json.dumps({
                "experiment_id": ws5_results["experiment_id"],
                "hypothesis_id": "WS5_5AXIS_GENERALIZATION_T1_TO_T4",
                "config_id": "frozen_v2.0_strict_zero_shot",
                "stage": "GENERALIZATION_CONFIRMATORY",
                "timestamp_utc": ws5_results["timestamp_utc"],
                "summary_path": str(out_p.relative_to(REPO)).replace("\\", "/"),
            }) + "\n")
    print(f"\n[DONE] Saved WS-5 5-Axis Generalization summary to {out_p}", flush=True)


if __name__ == "__main__":
    main()
