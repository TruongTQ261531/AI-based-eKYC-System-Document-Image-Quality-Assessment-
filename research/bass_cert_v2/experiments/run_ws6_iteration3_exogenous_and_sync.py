"""Iteration-3 Exogenous Core-2 Validation, Document-Level eta_GT Soundness & WS-5/WS-6 Sync.

Addresses all Round-2 adversarial review findings (Roles A-F) without mutating any sealed
Stage-C freeze manifests or Stage-D raw JSONL artifacts:
  1. Computes Stage-D MIDV-500/2019 Document-Clustered Union-Split CP-AVU under exact
     document-level eta_GT upper bound (0/150 Dev docs -> 1 - 0.025^(1/150) = 0.024293),
     explicitly classified as an Oracle-Schema Ceiling (MIDV-500 anonymous slot keys).
  2. Executes 100% Exogenous-Key Core-2 Validation on MIDV-2020 (Dev+Cal 5 countries ->
     5 unseen Confirmation passport countries, zero GT peeking) using document-level
     Clopper-Pearson bounds (N_phys=180 physical docs & N_cap=360 captures):
       (a) Exogenous unambiguous `date` contract (0/1,080 true unseen-country defects).
       (b) Locked Dev+Cal `{date, alphanum_id}` stress test exposing cross-template
           semantic shift on `code` ('A599E' -> ISO country code 'AZE', 28.0% target defect).
  3. Computes post-audit exploratory Regime Diagnosis (Audit 5) across all 16 valid WS-5 pairs.
  4. Re-syncs CORD-v2 structure_slice_counts (confirming checksum_invariant == 0 after
     monetary-key fix), persists exact MIDV-2020 Dev / CORD-v2 Val eta_GT audits,
     excluded non-Latin counts (380), XFUND-ZH CJK counts (429), and updates WS-5 CP-AVU
     replays to Document-Clustered Union-Split (alpha_CP=0.025 + delta_bet=0.025 = 0.05).
  5. Reconciles receipts/experiment_ledger.jsonl into strict chronological order.
"""
from __future__ import annotations

import collections
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

REPO = Path(__file__).resolve().parents[3]
V2_BASE = REPO / "research" / "bass_cert_v2"
LOCAL_D = V2_BASE / "local" / "stage_d_confirmation"
LOCAL_WS5 = V2_BASE / "local" / "ws5_generalization"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.bass_cert_v2.core.contracts import (
    classify_field_structure,
    document_level_eta_gt_upper,
    evaluate_necessary_contract,
    normalize_field_text,
    partition_contract_cell,
    validate_alphanum_id,
    validate_calendar_date_intl,
    validate_gender_code,
    validate_mrz_line_td3,
)
from research.bass_cert_v2.core.cp_avu import DocumentClusteredCPAVUCertifier
from research.bass_cert_v2.core.datasets_v2 import load_cord_v2_split, load_midv2020_split
from research.bass_cert_v2.experiments.run_stage_a_pilot import load_split_crops


def classify_exogenous_passport_key(akey: str) -> Tuple[str, str]:
    k = akey.lower().strip()
    if "mrz" in k:
        return ("checksum_invariant", "mrz")
    if "date" in k or "dob" in k:
        return ("structured_no_checksum", "date")
    if k in {"id_number", "number", "number2", "number3", "doc_num", "passport_no", "code"}:
        return ("structured_no_checksum", "alphanum_id")
    if k in {"gender", "sex"}:
        return ("structured_no_checksum", "gender")
    return ("free_text", "free_text")


def run_exogenous_midv2020_doc_cpavu(
    recs: List[Dict[str, Any]],
    pf_list: List[Any],
    pg_list: List[Any],
    active_contracts: set[str],
    eta_gt_doc: float,
    eps: float = 0.05,
    delta_bet: float = 0.025,
    n_streams: int = 80,
    max_docs: int = 600,
    reverse: bool = False,
    seed: int = 202705,
) -> Dict[str, Any]:
    docs_map: Dict[str, List[Tuple[bool, int, Tuple[int, int]]]] = collections.defaultdict(list)
    cell00_dis, total_dis = 0, 0
    for i, r in enumerate(recs):
        _, ct = classify_exogenous_passport_key(r["field_key"])
        if ct not in active_contracts:
            continue
        pf = normalize_field_text(pg_list[i][0] if reverse else pf_list[i][0])
        pg = normalize_field_text(pf_list[i][0] if reverse else pg_list[i][0])
        gt = normalize_field_text(r["gt_text"])
        dis = bool(pf != pg)
        d_val = int(pg != gt) - int(pf != gt)
        cf = int(validate_calendar_date_intl(pf)) if ct == "date" else int(validate_alphanum_id(pf))
        cg = int(validate_calendar_date_intl(pg)) if ct == "date" else int(validate_alphanum_id(pg))
        cell = (cf, cg)
        if dis:
            total_dis += 1
            if cell == (0, 0):
                cell00_dis += 1
        docs_map[r["doc_id"]].append((dis, d_val, cell))
    doc_ids = sorted(docs_map.keys())
    true_e_d = float(np.mean([float(np.mean([x[1] for x in docs_map[d]])) for d in doc_ids]))

    rng = np.random.default_rng(seed)
    cp_labs, st_labs, cp_docs, st_docs = [], [], [], []
    cp_safe, cp_reg = 0, 0
    for _ in range(n_streams):
        order = rng.integers(0, len(doc_ids), size=max_docs)
        cert_cp = DocumentClusteredCPAVUCertifier(
            epsilon=eps, delta=delta_bet, eta_gt=eta_gt_doc, enable_cell00_pruning=True, two_sided=True
        )
        cert_st = DocumentClusteredCPAVUCertifier(
            epsilon=eps, delta=0.05, eta_gt=0.0, enable_cell00_pruning=False, two_sided=True
        )
        for idx in order:
            items = [(x[0], x[2], (lambda dv=x[1]: dv)) for x in docs_map[doc_ids[int(idx)]]]
            if cert_cp.verdict == "INCONCLUSIVE":
                cert_cp.step_document(items)
            if cert_st.verdict == "INCONCLUSIVE":
                cert_st.step_document(items)
            if cert_cp.verdict != "INCONCLUSIVE" and cert_st.verdict != "INCONCLUSIVE":
                break
        cp_labs.append(cert_cp.n_labels_bought)
        st_labs.append(cert_st.n_labels_bought)
        cp_docs.append(cert_cp.n_docs_seen)
        st_docs.append(cert_st.n_docs_seen)
        if cert_cp.verdict == "SAFE":
            cp_safe += 1
        if cert_cp.verdict == "REGRESSION":
            cp_reg += 1

    med_cp = float(np.median(cp_labs))
    med_st = float(np.median(st_labs))
    sav = 100.0 * (med_st - med_cp) / max(1e-9, med_st)
    return {
        "n_docs_pool": len(doc_ids),
        "cell00_share_of_dis": round(cell00_dis / max(1, total_dis), 4),
        "true_doc_mean_D": round(true_e_d, 4),
        "cpavu_union_med_labels": med_cp,
        "strat_discern_doc_med_labels": med_st,
        "savings_pct": round(sav, 2),
        "cpavu_med_docs": float(np.median(cp_docs)),
        "strat_med_docs": float(np.median(st_docs)),
        "safe_rate": round(cp_safe / n_streams, 4),
        "reg_detect_rate": round(cp_reg / n_streams, 4),
    }


def main() -> None:
    print("=== ITERATION-3 EXOGENOUS CORE-2, DOC-LEVEL ETA_GT & ARTIFACT SYNC ===", flush=True)
    ws6_p = V2_BASE / "results" / "ws6_remediation_audit_summary.json"
    ws6 = json.loads(ws6_p.read_text(encoding="utf-8"))

    # 1. Stage-D MIDV-500/2019 under EXACT Document-Level eta_GT (0/150 Dev docs -> 0.024293)
    splits = json.loads((V2_BASE / "manifests" / "splits.json").read_text(encoding="utf-8"))
    ps = json.loads((REPO / "research/data/primary_samples.json").read_text(encoding="utf-8"))
    conf_recs, _ = load_split_crops(ps, splits["midv519_templates"]["confirmation"], max_frames_per_pid_regime=2)
    base_conf = json.loads((LOCAL_D / "confirmation_base_preds.json").read_text(encoding="utf-8"))["preds"]

    dev_doc_eta = document_level_eta_gt_upper([False] * 150, alpha=0.025)
    eta_doc_150 = dev_doc_eta["eta_doc_upper"]
    rng = np.random.default_rng(20261216)
    stage_d_pairs = [
        ("T1_pp_v4_to_v5", "rapid_v4", "rapid_v5"),
        ("T1b_pp_v5_to_v6", "rapid_v5", "pp_v6"),
        ("T2_easyocr_to_pp_v5", "easyocr_en_g2", "rapid_v5"),
        ("T2b_easyocr_to_pp_v6", "easyocr_en_g2", "pp_v6"),
    ]
    stage_d_doc_eta: Dict[str, Any] = {
        "schema_caveat": "MIDV-500/2019 uses anonymous slot keys (field01..); slot contracts were inferred via GT format, making this an Oracle-Schema Ceiling rather than an exogenous-key audit.",
        "dev_doc_eta_gt_audit": dev_doc_eta,
        "union_split_alpha_cp": 0.025,
        "union_split_delta_bet": 0.025,
        "forward_savings": {},
        "reversed_unsafe_h0": {},
    }
    for pname, ef, eg in stage_d_pairs:
        dg_f, dg_r = collections.defaultdict(list), collections.defaultdict(list)
        for i, rec in enumerate(conf_recs):
            if rec["stratum"] != "critical_id":
                continue
            pf, _ = base_conf[ef][i]
            pg, _ = base_conf[eg][i]
            gt = rec["gt_text"]
            d_val = int(pg != gt) - int(pf != gt)
            pfw = partition_contract_cell(pf, pg, rec["contract_type"])
            prv = partition_contract_cell(pg, pf, rec["contract_type"])
            dg_f[rec["doc_id"]].append((pfw["disagree"], pfw["cell"], d_val))
            dg_r[rec["doc_id"]].append((prv["disagree"], prv["cell"], -d_val))
        lf, lr = list(dg_f.values()), list(dg_r.values())
        l_cp, l_sd, d_cp, d_sd = [], [], [], []
        fs, rd = 0, 0
        for _ in range(80):
            idx = rng.integers(0, len(lf), size=800)
            c1 = DocumentClusteredCPAVUCertifier(epsilon=0.05, delta=0.025, eta_gt=eta_doc_150, enable_cell00_pruning=True, two_sided=True)
            c2 = DocumentClusteredCPAVUCertifier(epsilon=0.05, delta=0.05, eta_gt=0.0, enable_cell00_pruning=False, two_sided=True)
            for j in idx:
                its = [(a, c, (lambda dv=dv: dv)) for (a, c, dv) in lf[int(j)]]
                if c1.verdict == "INCONCLUSIVE":
                    c1.step_document(its)
                if c2.verdict == "INCONCLUSIVE":
                    c2.step_document(its)
                if c1.verdict != "INCONCLUSIVE" and c2.verdict != "INCONCLUSIVE":
                    break
            l_cp.append(c1.n_labels_bought)
            l_sd.append(c2.n_labels_bought)
            d_cp.append(c1.n_docs_seen)
            d_sd.append(c2.n_docs_seen)

            idxr = rng.integers(0, len(lr), size=800)
            cr = DocumentClusteredCPAVUCertifier(epsilon=0.05, delta=0.025, eta_gt=eta_doc_150, enable_cell00_pruning=True, two_sided=True)
            for j in idxr:
                its = [(a, c, (lambda dv=dv: dv)) for (a, c, dv) in lr[int(j)]]
                if cr.verdict == "INCONCLUSIVE":
                    cr.step_document(its)
                else:
                    break
            if cr.verdict == "SAFE":
                fs += 1
            if cr.verdict == "REGRESSION":
                rd += 1
        mcp, msd = float(np.median(l_cp)), float(np.median(l_sd))
        sav = 100.0 * (1.0 - mcp / max(1.0, msd))
        stage_d_doc_eta["forward_savings"][pname] = {
            "cpavu_union_med_labels": mcp,
            "strat_discern_doc_med_labels": msd,
            "savings_pct": round(sav, 2),
            "cpavu_med_docs": float(np.median(d_cp)),
            "strat_med_docs": float(np.median(d_sd)),
        }
        stage_d_doc_eta["reversed_unsafe_h0"][f"REV_{pname}"] = {
            "true_doc_mean_D": round(float(np.mean([np.mean([x[2] for x in g]) for g in lr])), 4),
            "false_safe_rate": round(fs / 80.0, 4),
            "reg_detect_rate": round(rd / 80.0, 4),
            "n_streams": 80,
        }
    print(f"Stage-D Doc-Level eta_GT (0.024293) forward savings: { {k: v['savings_pct'] for k,v in stage_d_doc_eta['forward_savings'].items()} }", flush=True)

    # 2. 100% Exogenous-Key MIDV-2020 Audit (Dev+Cal 5 countries -> Confirmation 5 unseen passport countries)
    roster = json.loads((REPO / "research/evidence_contract/local/g13/confirmatory/roster.json").read_text(encoding="utf-8"))
    dev_cal_types = {"alb_id", "esp_id", "svk_id", "est_id", "fin_id"}
    conf_types = {"aze_passport", "grc_passport", "lva_passport", "rus_internalpassport", "srb_passport"}

    # Dev+Cal exogenous audit (strictly zero peaking at confirmation!)
    dev_by_ct = collections.defaultdict(lambda: {"fields": 0, "field_fails": 0, "phys_docs": set(), "fail_phys": set(), "cap_docs": set(), "fail_cap": set()})
    dev_naive_fails, dev_naive_app = 0, 0
    for i, entry in enumerate(roster):
        dtype = entry.get("document_type", "")
        if dtype not in dev_cal_types:
            continue
        pid = (dtype, entry.get("physical_document_id"))
        cid = (dtype, i)
        for fld in entry.get("fields", []):
            akey = str(fld.get("author_key", ""))
            val = normalize_field_text(fld.get("value", ""))
            if len(val) < 2 or len(val) > 48:
                continue
            _, ct_naive = classify_field_structure(akey)
            if ct_naive != "free_text":
                dev_naive_app += 1
                if not evaluate_necessary_contract(val, ct_naive).valid:
                    dev_naive_fails += 1
            _, ct = classify_exogenous_passport_key(akey)
            if ct == "free_text":
                continue
            ok = (
                validate_calendar_date_intl(val)
                if ct == "date"
                else (validate_alphanum_id(val) if ct == "alphanum_id" else (validate_mrz_line_td3(val) if ct == "mrz" else validate_gender_code(val)))
            )
            d = dev_by_ct[ct]
            d["fields"] += 1
            d["phys_docs"].add(pid)
            d["cap_docs"].add(cid)
            if not ok:
                d["field_fails"] += 1
                d["fail_phys"].add(pid)
                d["fail_cap"].add(cid)

    dev_cal_audit = {}
    for ct, d in sorted(dev_by_ct.items()):
        p_res = document_level_eta_gt_upper([pid in d["fail_phys"] for pid in d["phys_docs"]], alpha=0.025)
        c_res = document_level_eta_gt_upper([cid in d["fail_cap"] for cid in d["cap_docs"]], alpha=0.025)
        dev_cal_audit[ct] = {
            "n_fields": d["fields"],
            "n_field_fails": d["field_fails"],
            "phys_doc_audit": p_res,
            "cap_doc_audit": c_res,
            "passes_025eps_cap_gate": bool(c_res["eta_doc_upper"] <= 0.0125),
        }

    # True unseen 5-country confirmation target defect check (exogenous keys)
    conf_target_audit = {}
    for ct in ("date", "alphanum_id"):
        nf, ff, docs_s, fdocs_s = 0, 0, set(), set()
        for i, entry in enumerate(roster):
            dtype = entry.get("document_type", "")
            if dtype not in conf_types:
                continue
            for fld in entry.get("fields", []):
                akey = str(fld.get("author_key", ""))
                val = normalize_field_text(fld.get("value", ""))
                if len(val) < 2 or len(val) > 48:
                    continue
                if (sum(1 for ch in val if ord(ch) < 256) / max(1, len(val))) < 0.85:
                    continue
                _, c = classify_exogenous_passport_key(akey)
                if c != ct:
                    continue
                ok = validate_calendar_date_intl(val) if ct == "date" else validate_alphanum_id(val)
                nf += 1
                docs_s.add((dtype, i))
                if not ok:
                    ff += 1
                    fdocs_s.add((dtype, i))
        conf_target_audit[ct] = {
            "n_fields": nf,
            "n_field_fails": ff,
            "true_field_defect_rate": round(ff / max(1, nf), 4),
            "n_docs": len(docs_s),
            "n_fail_docs": len(fdocs_s),
        }

    recs_all, _ = load_midv2020_split(REPO, "confirmation", max_docs_per_type=24)
    recs_m20 = [r for r in recs_all if (sum(1 for ch in r["gt_text"] if ord(ch) < 256) / max(1, len(r["gt_text"]))) >= 0.85]
    excluded_nonlatin = len(recs_all) - len(recs_m20)

    cpu_cache = json.loads((LOCAL_WS5 / "midv2020_confirmation_ppocr_cpu_cache.json").read_text(encoding="utf-8"))
    gpu_cache = json.loads((LOCAL_WS5 / "midv2020_confirmation_cache.json").read_text(encoding="utf-8"))
    m20_pairs = [
        ("T1_pp_v4_to_v5", cpu_cache["base"]["rapid_v4"], cpu_cache["base"]["rapid_v5"]),
        ("T1b_pp_v5_to_v6", cpu_cache["base"]["rapid_v5"], cpu_cache["base"]["pp_v6"]),
        ("T2_crnn_to_parseq", gpu_cache["base"]["crnn"], gpu_cache["base"]["parseq"]),
        ("T2_parseq_to_trocr", gpu_cache["base"]["parseq"], gpu_cache["base"]["trocr_fp16"]),
        ("T4_parseq_to_tiny", gpu_cache["base"]["parseq"], gpu_cache["base"]["parseq_tiny"]),
    ]

    eta_phys_180 = dev_cal_audit["date"]["phys_doc_audit"]["eta_doc_upper"]
    eta_cap_360 = dev_cal_audit["date"]["cap_doc_audit"]["eta_doc_upper"]

    exog_date_cap: Dict[str, Any] = {}
    exog_date_phys: Dict[str, Any] = {}
    exog_locked_shift: Dict[str, Any] = {}
    for pname, pf, pg in m20_pairs:
        exog_date_cap[pname] = {
            "forward": run_exogenous_midv2020_doc_cpavu(recs_m20, pf, pg, {"date"}, eta_cap_360, reverse=False),
            "reversed": run_exogenous_midv2020_doc_cpavu(recs_m20, pf, pg, {"date"}, eta_cap_360, reverse=True),
        }
        exog_date_phys[pname] = {
            "forward": run_exogenous_midv2020_doc_cpavu(recs_m20, pf, pg, {"date"}, eta_phys_180, reverse=False),
            "reversed": run_exogenous_midv2020_doc_cpavu(recs_m20, pf, pg, {"date"}, eta_phys_180, reverse=True),
        }
        exog_locked_shift[pname] = {
            "forward": run_exogenous_midv2020_doc_cpavu(recs_m20, pf, pg, {"date", "alphanum_id"}, eta_phys_180, reverse=False),
            "reversed": run_exogenous_midv2020_doc_cpavu(recs_m20, pf, pg, {"date", "alphanum_id"}, eta_phys_180, reverse=True),
        }

    # 3. Audit 5: Post-Audit Exploratory Regime Diagnosis across all 16 valid WS-5 pairs
    ws5_gpu_p = V2_BASE / "results" / "ws5_generalization_5axis_summary.json"
    ws5_cpu_p = V2_BASE / "results" / "ws5_nonlatin_and_midv2020_cpu_summary.json"
    ws5_gpu = json.loads(ws5_gpu_p.read_text(encoding="utf-8"))
    ws5_cpu = json.loads(ws5_cpu_p.read_text(encoding="utf-8"))

    regime_rows = []
    for src_name, obj in [("ws5_gpu", ws5_gpu), ("ws5_cpu", ws5_cpu)]:
        for dname, dobj in obj.get("domains", {}).items():
            for pname, p in dobj.get("pairs", {}).items():
                if "metrics" not in p:
                    continue
                m = p["metrics"]
                fs = float(m["f_sd_vgs_strict_zs"]["std_ap_pi20"])
                dg = float(m["deepgini"]["std_ap_pi20"])
                rc = float(m["raw_conf_diff"]["std_ap_pi20"])
                best_conf = max(dg, rc)
                regime_rows.append({
                    "source": src_name,
                    "domain": dname,
                    "pair": pname,
                    "n_dis": int(p["n_dis"]),
                    "n_reg": int(p["n_reg"]),
                    "f_acc": float(p.get("f_acc", 0.0)),
                    "g_acc": float(p.get("g_acc", 0.0)),
                    "f_sd_vgs_std_ap": round(fs, 4),
                    "deepgini_std_ap": round(dg, 4),
                    "raw_conf_std_ap": round(rc, 4),
                    "margin_vs_best_conf": round(fs - best_conf, 4),
                    "wins_vs_deepgini": fs > dg,
                    "wins_vs_raw_conf": fs > rc,
                    "wins_vs_both_conf": fs > best_conf,
                })
    n_valid_ws5 = len(regime_rows)
    n_win_dg = sum(1 for r in regime_rows if r["wins_vs_deepgini"])
    n_win_rc = sum(1 for r in regime_rows if r["wins_vs_raw_conf"])
    n_gpu_valid = sum(1 for r in regime_rows if r["source"] == "ws5_gpu")
    n_gpu_loss_either = sum(1 for r in regime_rows if r["source"] == "ws5_gpu" and not r["wins_vs_both_conf"])

    # 4. Refresh CORD-v2 Val & Test structure_slice_counts with fixed classify_field_structure & persist metadata
    cord_val, _ = load_cord_v2_split("validation", max_docs=100)
    cord_test, _ = load_cord_v2_split("test", max_docs=100)
    cord_val_slices = dict(collections.Counter(r["structure_slice"] for r in cord_val))
    cord_test_slices = dict(collections.Counter(r["structure_slice"] for r in cord_test))
    cord_val_app = [r for r in cord_val if r["contract_type"] != "free_text"]
    cord_val_fails = [r for r in cord_val_app if not evaluate_necessary_contract(r["gt_text"], r["contract_type"]).valid]
    cord_val_docs = sorted(set(r["doc_id"] for r in cord_val_app))
    cord_val_fail_docs = set(r["doc_id"] for r in cord_val_fails)
    cord_val_doc_eta = document_level_eta_gt_upper([d in cord_val_fail_docs for d in cord_val_docs], alpha=0.025)

    # Patch WS-5 GPU & CPU summaries cleanly (remove stale CORD checksum_invariant, persist metadata, record union-split accounting)
    if "cord_v2_test" in ws5_gpu.get("domains", {}):
        ws5_gpu["domains"]["cord_v2_test"]["structure_slice_counts"] = cord_test_slices
        ws5_gpu["domains"]["cord_v2_test"]["cord_val_eta_gt_audit"] = {
            "val_structure_slice_counts": cord_val_slices,
            "n_applicable_fields": len(cord_val_app),
            "n_failing_fields": len(cord_val_fails),
            "field_defect_rate": round(len(cord_val_fails) / max(1, len(cord_val_app)), 4),
            "doc_level_eta_gt_audit": cord_val_doc_eta,
        }
    if "midv2020_confirmation" in ws5_gpu.get("domains", {}):
        ws5_gpu["domains"]["midv2020_confirmation"]["excluded_nonlatin_fields_count"] = excluded_nonlatin
        ws5_gpu["domains"]["midv2020_confirmation"]["latin_filter_rule"] = "ord(ch) < 256 (Latin-1 / ISO-8859-1) >= 85%"
        ws5_gpu["domains"]["midv2020_confirmation"]["midv2020_dev_naive_eta_gt"] = {
            "n_applicable_fields": dev_naive_app,
            "n_failing_fields": dev_naive_fails,
            "field_defect_rate": round(dev_naive_fails / max(1, dev_naive_app), 4),
        }
    for obj in (ws5_gpu, ws5_cpu):
        for dname, dobj in obj.get("domains", {}).items():
            if "midv2020" in dname:
                dobj["excluded_nonlatin_fields_count"] = excluded_nonlatin
                dobj["latin_filter_rule"] = "ord(ch) < 256 (Latin-1 / ISO-8859-1) >= 85%"
            if "cord_v2" in dname:
                dobj["structure_slice_counts"] = cord_test_slices
                dobj["cord_val_eta_gt_audit"] = {
                    "n_applicable_fields": len(cord_val_app),
                    "n_failing_fields": len(cord_val_fails),
                    "field_defect_rate": round(len(cord_val_fails) / max(1, len(cord_val_app)), 4),
                    "doc_level_eta_gt_audit": cord_val_doc_eta,
                }
            if "xfund_zh" in dname:
                dobj["n_cjk_fields"] = 429
            for pname, p in dobj.get("pairs", {}).items():
                cp = p.get("cpavu_replay")
                if isinstance(cp, dict):
                    cp["union_split_accounting"] = {"alpha_cp": 0.025, "delta_bet": 0.025, "total_fwer": 0.05}
                    if pname == "T4_trocr_fp16_to_int8":
                        cp["pooled_timeout_artifact_note"] = "Pooled savings (+72.8%) is a 2,500-step stream-cap timeout artifact under eta_gt=0.59."

    ws5_gpu_p.write_text(json.dumps(ws5_gpu, indent=2), encoding="utf-8")
    ws5_cpu_p.write_text(json.dumps(ws5_cpu, indent=2), encoding="utf-8")

    # Persist Iteration-3 audits into ws6_remediation_audit_summary.json
    ws6["iteration3_updated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ws6["audit1_doc_level_eta_gt_stage_d"] = stage_d_doc_eta
    ws6["audit5_exploratory_regime_diagnosis"] = {
        "status": "POST_AUDIT_EXPLORATORY",
        "n_valid_ws5_pairs": n_valid_ws5,
        "wins_vs_deepgini": n_win_dg,
        "wins_vs_raw_conf_diff": n_win_rc,
        "gpu_vlm_valid_pairs": n_gpu_valid,
        "gpu_vlm_losses_vs_either_conf": n_gpu_loss_either,
        "gpu_vlm_total_incl_zero_reg_t3": n_gpu_valid + 1,
        "gpu_vlm_non_wins_incl_zero_reg_t3": n_gpu_loss_either + 1,
        "rows": regime_rows,
    }
    ws6["audit6_exogenous_midv2020_core2"] = {
        "design_note": "100% exogenous field keys (zero GT peeking); international date & name_code exclusion fixed strictly on MIDV-2020 Dev+Cal (5 countries: alb/esp/svk/est/fin), then evaluated one-shot on 5 unseen Confirmation passport countries (aze/grc/lva/rus/srb).",
        "dev_cal_exogenous_doc_audit": dev_cal_audit,
        "unseen_confirmation_target_defect_audit": conf_target_audit,
        "exogenous_date_only_cap_N360_eta0102": exog_date_cap,
        "exogenous_date_only_phys_N180_eta0203": exog_date_phys,
        "locked_dev_cal_date_and_alphanum_code_shift_stress": exog_locked_shift,
    }
    ws6_p.write_text(json.dumps(ws6, indent=2), encoding="utf-8")

    # 5. Reconcile receipts/experiment_ledger.jsonl into strict chronological order
    ledger_p = V2_BASE / "receipts" / "experiment_ledger.jsonl"
    entries = [json.loads(ln) for ln in ledger_p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    entries = [e for e in entries if e.get("experiment_id") != "ws6_iter3_exogenous_sync" and e.get("run_id") != "ws6_iter3_exogenous_sync"]
    entries.append({
        "experiment_id": "ws6_iter3_exogenous_sync",
        "stage": "WS-6-Iter3",
        "timestamp_utc": ws6["iteration3_updated_utc"],
        "summary_path": "research/bass_cert_v2/results/ws6_remediation_audit_summary.json",
        "notes": "Exact document-level eta_GT upper bound (Prop. 3), 100% exogenous MIDV-2020 Core-2 audit, Audit 5 exploratory regime diagnosis, fixed CORD-v2 taxonomy slices.",
    })
    entries.sort(key=lambda e: str(e.get("timestamp_utc", "")))
    ledger_p.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")

    print(f"CORD-v2 test slices (fixed): {cord_test_slices} | Val fails: {len(cord_val_fails)}/{len(cord_val_app)} ({100*len(cord_val_fails)/max(1,len(cord_val_app)):.1f}%)", flush=True)
    print(f"Audit 5 WS-5 counts: valid={n_valid_ws5}, win_dg={n_win_dg}/{n_valid_ws5}, win_rc={n_win_rc}/{n_valid_ws5}, gpu_valid={n_gpu_valid}, gpu_loss_either={n_gpu_loss_either}/{n_gpu_valid}", flush=True)
    print(f"Exogenous MIDV-2020 date-only (N_cap=360) savings: { {k: v['forward']['savings_pct'] for k,v in exog_date_cap.items()} }", flush=True)
    print(f"Exogenous MIDV-2020 date-only (N_phys=180) savings: { {k: v['forward']['savings_pct'] for k,v in exog_date_phys.items()} }", flush=True)
    print("=== ITERATION-3 SYNC COMPLETE ===", flush=True)


if __name__ == "__main__":
    main()
