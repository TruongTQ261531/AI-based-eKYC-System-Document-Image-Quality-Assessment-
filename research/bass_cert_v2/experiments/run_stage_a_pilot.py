"""WS-1 Stage A Core Feasibility Pilot on Clean Template-Disjoint eKYC Dev Split.

Strict anti-leakage design:
- Uses ONLY the 16 Dev templates of MIDV-500/2019 (deterministic SHA-256 partition of 50 templates:
  16 Dev | 10 Cal | 24 Confirmation Holdout — 0% overlap on doc_id, clip_id, template_id, vendor_id).
- Includes ALL 3 Axis-5 field structure slices:
  (a) checksum_invariant (MRZ), (b) structured_no_checksum (dates, IDs, gender), (c) free_text (names, places).
- Runs REAL OCR inference across 3 local engines (PP-OCRv4, PP-OCRv5, PP-OCRv6, EasyOCR, Tesseract v5.5)
  using a shared per-crop prediction cache under gitignored `research/bass_cert_v2/local/stage_a_pilot/`.
- Measures directly from real data:
  N_docs_dis, N_fields_dis, N_reg, natural Type-1/2 & Old-SH/New-SH rates (independent of SD-VGS),
  eta_GT audit, optical band separation vs h_char, SD-VGS vs 11 baselines (overall & free-text only!),
  CP-AVU vs Stratified DISCERN vs Global vs IPW under same estimand, ICC/deff, doc-clustered bootstrap SD,
  updated clustered power analysis, and real wall-clock latency!
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import cv2
import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[3]
V2_BASE = REPO / "research" / "bass_cert_v2"
LOCAL_PILOT = V2_BASE / "local" / "stage_a_pilot"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.bass_cert_v2.core.contracts import (
    audit_eta_gt,
    normalize_field_text,
    partition_contract_cell,
    validate_alphanum_id,
    validate_calendar_date,
    validate_gender_code,
    validate_mrz_line_td3,
    validate_numeric_id,
)
from research.bass_cert_v2.core.sd_vgs import (
    DEFAULT_DEGRADED_SPEC,
    DEFAULT_LEGIBLE_SPEC,
    apply_operational_op,
    classify_sd_vgs_3way,
    compute_band_stability,
    estimate_char_height,
    fit_logz_source_stats,
    normalized_edit_distance,
    sd_vgs_logz_score,
    sd_vgs_ratio_score,
)
from research.bass_cert_v2.core.cp_avu import (
    CPAVUCertifier,
    GlobalDISCERNCertifier,
    IPWStratifiedDISCERNCertifier,
    StratifiedDISCERNCertifier,
    aligned_global_epsilon,
    document_clustered_deff,
)
from research.bass_cert_v2.core.baselines import (
    auxiliary_ocr_proxy_scores,
    deepgini_scores,
    ecdf_only_scores,
    fit_and_score_riskblend_proxy,
    fit_word_temperature,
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
    clustered_power_n_docs,
    cost_aware_apfd,
    document_clustered_paired_bootstrap,
    holm_bonferroni,
    precision_at_budget,
    prevalence_standardized_ap,
    recall_at_budget,
    sh_fpr_at_budget,
)

TESS_EXE = str((REPO / "research/evidence_contract/local/g13/independent_ocr/bin/tesseract.exe").resolve())
TESS_DATA = str((REPO / "research/evidence_contract/local/g13/independent_ocr/bin/tessdata").resolve())
REGIMES = ("Clean", "Blur", "Dark", "Distorted", "Cropped")


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def infer_template_slot_contract(gt_template_value: str) -> Tuple[str, str]:
    """Derive static document-template slot schema (known prior to OCR in eKYC template specs).

    Returns (structure_slice, contract_type):
      - MRZ line -> ('checksum_invariant', 'mrz')
      - Calendar date -> ('structured_no_checksum', 'date')
      - Pure numeric ID (>=5 digits) -> ('structured_no_checksum', 'numeric_id')
      - Alphanumeric ID (contains digit & len 5-20, no spaces or single short code) -> ('structured_no_checksum', 'alphanum_id')
      - Gender code -> ('structured_no_checksum', 'gender')
      - Otherwise (names, surnames, addresses, places, nationalities) -> ('free_text', 'free_text')
    """
    s = normalize_field_text(gt_template_value)
    if not s:
        return ("free_text", "free_text")
    compact = re.sub(r"\s+", "", s)
    if len(compact) in (30, 36, 44) and "<<" in compact:
        return ("checksum_invariant", "mrz")
    if validate_calendar_date(s):
        return ("structured_no_checksum", "date")
    if validate_gender_code(s):
        return ("structured_no_checksum", "gender")
    if validate_numeric_id(s, min_digits=5, max_len=24):
        return ("structured_no_checksum", "numeric_id")
    if 5 <= len(compact) <= 20 and validate_alphanum_id(s, min_len=5, max_len=20) and len(s.split()) <= 2:
        # Exclude street addresses that happen to contain house numbers by checking alphabetic ratio
        n_alpha = sum(c.isalpha() for c in compact)
        n_dig = sum(c.isdigit() for c in compact)
        if n_dig >= 3 and n_dig >= 0.35 * len(compact):
            return ("structured_no_checksum", "alphanum_id")
    return ("free_text", "free_text")


def warp_gt_quad(img: np.ndarray, quad) -> Tuple[np.ndarray, np.ndarray]:
    src = np.asarray(quad, dtype=np.float32)
    w = max(320, int(round(max(np.linalg.norm(src[1] - src[0]), np.linalg.norm(src[2] - src[3])))))
    h = max(200, int(round(max(np.linalg.norm(src[3] - src[0]), np.linalg.norm(src[2] - src[1])))))
    scale = 1000.0 / max(w, h)
    tw, th = max(160, int(round(w * scale))), max(100, int(round(h * scale)))
    dst = np.array([[0, 0], [tw - 1, 0], [tw - 1, th - 1], [0, th - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(img, M, (tw, th), flags=cv2.INTER_CUBIC), M


def crop_from_quad(warped: np.ndarray, M: np.ndarray, field_quad, pad_ratio: float = 0.14):
    pts = np.asarray(field_quad, dtype=np.float32).reshape(-1, 1, 2)
    tpts = cv2.perspectiveTransform(pts, M).reshape(-1, 2)
    H, W = warped.shape[:2]
    x0, y0 = float(tpts[:, 0].min()), float(tpts[:, 1].min())
    x1, y1 = float(tpts[:, 0].max()), float(tpts[:, 1].max())
    bh = max(4.0, y1 - y0)
    if x1 <= 2 or y1 <= 2 or x0 >= W - 2 or y0 >= H - 2:
        return None
    p = pad_ratio * bh
    ix0, iy0 = max(0, int(math.floor(x0 - p))), max(0, int(math.floor(y0 - p)))
    ix1, iy1 = min(W, int(math.ceil(x1 + p))), min(H, int(math.ceil(y1 + p)))
    if ix1 - ix0 < 8 or iy1 - iy0 < 6:
        return None
    return warped[iy0:iy1, ix0:ix1].copy()


def build_template_disjoint_splits(ps: List[Dict[str, Any]]) -> Dict[str, List[int]]:
    """Deterministic SHA-256 partition of all 50 MIDV-500/2019 templates:
    16 Dev | 10 Cal | 24 Confirmation Holdout (0% overlap on template_id, clip_id, doc_id).
    """
    pids = sorted({int(x["physical_id"]) for x in ps})
    ranked = sorted(pids, key=lambda pid: sha256_str(f"bass-cert-v2-midv519-split/{pid}"))
    return {
        "dev": sorted(ranked[:16]),
        "cal": sorted(ranked[16:26]),
        "confirmation": sorted(ranked[26:]),
    }


def load_split_crops(
    ps: List[Dict[str, Any]],
    allowed_pids: List[int],
    max_frames_per_pid_regime: int = 2,
) -> Tuple[List[Dict[str, Any]], List[np.ndarray]]:
    """Load real field crops (all 3 Axis-5 slices: checksum, structured, free-text) from allowed templates."""
    pid_set = set(allowed_pids)
    by_pid_q = defaultdict(list)
    for x in ps:
        if int(x["physical_id"]) in pid_set:
            by_pid_q[(int(x["physical_id"]), x.get("quality_label", "Clean"))].append(x)

    # First infer static template slot schema from Clean reference per (pid, field_key)
    slot_schema: Dict[Tuple[int, str], Tuple[str, str]] = {}
    for pid in allowed_pids:
        clean_frames = by_pid_q.get((pid, "Clean"), [])
        if clean_frames:
            for fld in clean_frames[0]["fields"]:
                slot_schema[(pid, fld["key"])] = infer_template_slot_contract(fld["text"])

    records: List[Dict[str, Any]] = []
    crops: List[np.ndarray] = []

    for pid in sorted(allowed_pids):
        for q in REGIMES:
            cands = sorted(by_pid_q.get((pid, q), []), key=lambda r: sha256_str(r["uid"]))
            # Select distinct clips where possible
            chosen = []
            seen_clips = set()
            for c in cands:
                clip_dir = Path(c["relative_path"]).parent.name
                if clip_dir not in seen_clips:
                    chosen.append(c)
                    seen_clips.add(clip_dir)
                if len(chosen) >= max_frames_per_pid_regime:
                    break
            for fr in chosen:
                img_path = REPO.parent.parent / "full_dataset_original" / fr["relative_path"]
                if not img_path.exists():
                    img_path = REPO / "full_dataset_original" / fr["relative_path"]
                img = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
                if img is None:
                    continue
                warped, M = warp_gt_quad(img, fr["gt"])
                clip_id = f"{fr['source']}_t{pid:02d}_{Path(fr['relative_path']).parent.name}"
                doc_id = f"{fr['uid']}"
                for fld in fr["fields"]:
                    gt_txt = normalize_field_text(fld["text"])
                    if len(gt_txt) < 2 or len(gt_txt) > 48:
                        continue
                    # Keep Latin/ASCII-compatible fields for Latin OCR models (report non-Latin separately on XFUND!)
                    ascii_ratio = sum(1 for c in gt_txt if ord(c) < 256) / max(1, len(gt_txt))
                    if ascii_ratio < 0.85:
                        continue
                    crop = crop_from_quad(warped, M, fld["quad"])
                    if crop is None:
                        continue
                    s_slice, c_type = slot_schema.get((pid, fld["key"]), infer_template_slot_contract(gt_txt))
                    hc = estimate_char_height(crop)
                    stratum = "critical_id" if s_slice in ("checksum_invariant", "structured_no_checksum") else "auxiliary_free_text"
                    records.append({
                        "idx": len(records),
                        "doc_id": doc_id,
                        "clip_id": clip_id,
                        "template_id": f"midv_t{pid:02d}",
                        "vendor_id": f"midv_t{pid:02d}",
                        "source": fr["source"],
                        "quality_label": q,
                        "field_id": f"{doc_id}__{fld['key']}",
                        "field_key": fld["key"],
                        "gt_text": gt_txt,
                        "structure_slice": s_slice,
                        "contract_type": c_type,
                        "stratum": stratum,
                        "h_char": round(float(hc), 2),
                        "crop_h": int(crop.shape[0]),
                        "crop_w": int(crop.shape[1]),
                    })
                    crops.append(crop)
    return records, crops


def make_local_reader(reader_name: str, threads: int = 4) -> Callable[[List[np.ndarray]], List[Tuple[str, float]]]:
    from research.recovery_assets import CACHE, prepare
    from research.evidence_contract.g13.confirmatory_acquire import PRIVATE as G13_PRIVATE
    from research.evidence_contract.g13.qualification import ASSETS

    if reader_name in ("rapid_v4", "rapid_v5", "pp_v6"):
        prepare()
        from rapidocr_onnxruntime import RapidOCR
        if reader_name == "rapid_v4":
            eng = RapidOCR(intra_op_num_threads=threads, inter_op_num_threads=1, rec_batch_num=32)
        elif reader_name == "rapid_v5":
            latin = (CACHE / "latin_PP-OCRv5_rec_mobile.onnx").resolve()
            eng = RapidOCR(intra_op_num_threads=threads, inter_op_num_threads=1, rec_batch_num=32, rec_model_path=str(latin))
        else:
            v6_keys = G13_PRIVATE / "v6_rec_ctc_keys.txt"
            eng = RapidOCR(
                intra_op_num_threads=threads, inter_op_num_threads=1, rec_batch_num=32,
                rec_model_path=str((ASSETS / "v6_rec.onnx").resolve()),
                rec_keys_path=str(v6_keys.resolve()), rec_img_shape=[3, 48, 320],
            )
        rec = eng.text_rec

        def fn(batch_crops: List[np.ndarray]) -> List[Tuple[str, float]]:
            if not batch_crops:
                return []
            res, _ = rec(batch_crops)
            return [(normalize_field_text(t), float(c) if c is not None and math.isfinite(float(c)) else 0.0) for t, c in res]

        return fn

    if reader_name == "easyocr_en_g2":
        import torch
        import easyocr
        from easyocr.recognition import get_text
        from easyocr.easyocr import imgH
        torch.set_num_threads(threads)
        e_dir = (REPO.parent.parent / "models/easyocr").resolve()
        if not e_dir.exists():
            e_dir = (REPO / "models/easyocr").resolve()
        reader = easyocr.Reader(["en"], gpu=False, model_storage_directory=str(e_dir), download_enabled=False, verbose=False)
        ignore_char = "".join(set(reader.character) - set(reader.lang_char))

        def fn(batch_crops: List[np.ndarray]) -> List[Tuple[str, float]]:
            if not batch_crops:
                return []
            n_b = len(batch_crops)
            resized = []
            for idx_c, c in enumerate(batch_crops):
                g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY) if c.ndim == 3 else c
                h, w = g.shape[:2]
                ratio = max(0.5, min(12.0, w / max(1.0, float(h))))
                nw = max(16, int(math.ceil(imgH * ratio)))
                rc = cv2.resize(g, (nw, imgH), interpolation=cv2.INTER_CUBIC)
                resized.append((nw, idx_c, rc))
            resized.sort(key=lambda x: x[0])
            out: List[Tuple[str, float]] = [("", 0.0)] * n_b
            chunk_sz = 32
            for start in range(0, n_b, chunk_sz):
                chunk = resized[start: start + chunk_sz]
                max_w = max(x[0] for x in chunk)
                img_list = [([[0, 0], [x[0], 0], [x[0], imgH], [0, imgH]], x[2]) for x in chunk]
                res = get_text(
                    reader.character, imgH, int(max_w), reader.recognizer, reader.converter,
                    img_list, ignore_char, "greedy", 5, chunk_sz, 0.0, 0.5, 0.003, 0, reader.device,
                )
                for (_, orig_i, _), item in zip(chunk, res):
                    txt = normalize_field_text(item[1])
                    cf = float(item[2])
                    out[orig_i] = (txt, cf if math.isfinite(cf) else 0.0)
            return out

        return fn

    if reader_name == "tesseract_v5":
        def one(c: np.ndarray) -> Tuple[str, float]:
            h, w = c.shape[:2]
            if h < 32:
                sc = 32.0 / max(1, h)
                img_in = cv2.resize(c, (min(900, max(8, int(w * sc))), 32), interpolation=cv2.INTER_CUBIC)
            elif w > 900:
                sc = 900.0 / w
                img_in = cv2.resize(c, (900, max(16, int(h * sc))), interpolation=cv2.INTER_AREA)
            else:
                img_in = c
            ok, buf = cv2.imencode(".png", img_in)
            if not ok:
                return "", 0.0
            try:
                proc = subprocess.run(
                    [TESS_EXE, "stdin", "stdout", "--tessdata-dir", TESS_DATA, "-l", "eng", "--psm", "7", "tsv"],
                    input=buf.tobytes(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=20,
                )
            except subprocess.TimeoutExpired:
                return "", 0.0
            words, confs = [], []
            for ln in proc.stdout.decode("utf-8", errors="ignore").splitlines()[1:]:
                parts = ln.split("\t")
                if len(parts) >= 12:
                    txt = parts[11].strip()
                    try:
                        cf = float(parts[10])
                    except ValueError:
                        cf = -1.0
                    if txt and cf >= 0:
                        words.append(txt)
                        confs.append(cf / 100.0)
            return normalize_field_text(" ".join(words)), (float(np.mean(confs)) if confs else 0.0)

        def fn(batch_crops: List[np.ndarray]) -> List[Tuple[str, float]]:
            if not batch_crops:
                return []
            with ThreadPoolExecutor(max_workers=threads) as ex:
                return list(ex.map(one, batch_crops))

        return fn

    raise ValueError(f"Unknown reader: {reader_name}")


def run_shared_inference_and_probing(
    records: List[Dict[str, Any]],
    crops: List[np.ndarray],
    engine_names: List[str],
    cache_dir: Path,
) -> Dict[str, Any]:
    """Run shared base inference for each engine, then run multi-band probing ONCE per engine on union of disagreements."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    base_cache_path = cache_dir / "pilot_base_preds.json"
    probe_cache_path = cache_dir / "pilot_band_probes.json"

    base_preds: Dict[str, List[List[Any]]] = {}
    base_timings: Dict[str, float] = {}
    if base_cache_path.exists():
        saved = json.loads(base_cache_path.read_text(encoding="utf-8"))
        base_preds = saved["preds"]
        base_timings = saved["timings_sec"]

    for eng in engine_names:
        if eng in base_preds and len(base_preds[eng]) == len(crops):
            print(f"  [CACHE HIT] base {eng}: {len(crops)} crops", flush=True)
            continue
        print(f"  [RUN BASE] {eng} on {len(crops)} Dev crops...", flush=True)
        fn = make_local_reader(eng, threads=4)
        t0 = time.perf_counter()
        outs = fn(crops)
        dt = time.perf_counter() - t0
        base_preds[eng] = [[t, float(c)] for t, c in outs]
        base_timings[eng] = round(dt, 3)
        print(f"    -> {eng} base done in {dt:.2f}s ({1000.0 * dt / max(1, len(crops)):.2f} ms/crop)", flush=True)
        base_cache_path.write_text(json.dumps({"preds": base_preds, "timings_sec": base_timings}), encoding="utf-8")

    # Union of indices where ANY of the primary upgrade pairs disagree (shared probing cache!)
    primary_pairs = [
        ("rapid_v4", "rapid_v5"),
        ("rapid_v5", "pp_v6"),
        ("easyocr_en_g2", "rapid_v5"),
        ("easyocr_en_g2", "pp_v6"),
    ]
    dis_indices = sorted({
        i for i in range(len(crops))
        if any(base_preds[f][i][0] != base_preds[g][i][0] for f, g in primary_pairs if f in base_preds and g in base_preds)
    })
    print(f"  Union of disagreeing Dev fields across 4 pairs: {len(dis_indices)} / {len(crops)}", flush=True)

    # Pre-generate crop-height-normalized views once
    n_leg = len(DEFAULT_LEGIBLE_SPEC)
    n_deg = len(DEFAULT_DEGRADED_SPEC)
    stride = n_leg + n_deg
    probe_cache: Dict[str, Any] = {}
    if probe_cache_path.exists():
        probe_cache = json.loads(probe_cache_path.read_text(encoding="utf-8"))

    probe_engines = ["rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2"]
    all_views: Optional[List[np.ndarray]] = None

    for eng in probe_engines:
        if eng in probe_cache and probe_cache.get("dis_indices") == dis_indices:
            print(f"  [CACHE HIT] band probes {eng}: {len(dis_indices)} fields x {stride} views", flush=True)
            continue
        if all_views is None:
            all_views = []
            for idx in dis_indices:
                c = crops[idx]
                hc = records[idx]["h_char"]
                for op, val in DEFAULT_LEGIBLE_SPEC:
                    all_views.append(apply_operational_op(c, op, val, h_char=hc))
                for op, val in DEFAULT_DEGRADED_SPEC:
                    all_views.append(apply_operational_op(c, op, val, h_char=hc))
        print(f"  [RUN PROBES] {eng} on {len(all_views)} views ({len(dis_indices)} x {stride})...", flush=True)
        fn = make_local_reader(eng, threads=4)
        t0 = time.perf_counter()
        outs = fn(all_views)
        dt = time.perf_counter() - t0
        eng_rows = {}
        for pos, idx in enumerate(dis_indices):
            seg = [t for t, _ in outs[pos * stride: (pos + 1) * stride]]
            bp = base_preds[eng][idx][0]
            h_leg = compute_band_stability(bp, seg[:n_leg], exact_match=False)
            h_deg = compute_band_stability(bp, seg[n_leg:], exact_match=False)
            h_leg_em = compute_band_stability(bp, seg[:n_leg], exact_match=True)
            h_deg_em = compute_band_stability(bp, seg[n_leg:], exact_match=True)
            eng_rows[str(idx)] = {
                "h_leg": round(h_leg, 6),
                "h_deg": round(h_deg, 6),
                "h_leg_em": round(h_leg_em, 6),
                "h_deg_em": round(h_deg_em, 6),
                "leg_preds": seg[:n_leg],
                "deg_preds": seg[n_leg:],
            }
        probe_cache["dis_indices"] = dis_indices
        probe_cache[eng] = eng_rows
        probe_cache.setdefault("timings_sec", {})[eng] = round(dt, 3)
        print(f"    -> {eng} probes done in {dt:.2f}s ({1000.0 * dt / max(1, len(dis_indices)):.2f} ms/disagreeing-crop)", flush=True)
        probe_cache_path.write_text(json.dumps(probe_cache), encoding="utf-8")

    return {"base_preds": base_preds, "base_timings": base_timings, "probes": probe_cache}


def evaluate_pilot_pair(
    pair_name: str,
    eng_f: str,
    eng_g: str,
    aux_eng: str,
    records: List[Dict[str, Any]],
    cache_bundle: Dict[str, Any],
) -> Dict[str, Any]:
    bp = cache_bundle["base_preds"]
    pr = cache_bundle["probes"]

    all_rows = []
    dis_rows = []
    # Fit Word-Level Temperature Scaling strictly on ALL Dev predictions of eng_f and eng_g
    confs_f_all = [bp[eng_f][i][1] for i in range(len(records))]
    acc_f_all = [1 if bp[eng_f][i][0] == records[i]["gt_text"] else 0 for i in range(len(records))]
    confs_g_all = [bp[eng_g][i][1] for i in range(len(records))]
    acc_g_all = [1 if bp[eng_g][i][0] == records[i]["gt_text"] else 0 for i in range(len(records))]
    temp_f = fit_word_temperature(confs_f_all, acc_f_all)
    temp_g = fit_word_temperature(confs_g_all, acc_g_all)

    # Fit Source-Standardized SD-VGS-LogZ stats on all probed Dev rows for each engine
    pf_all = pr[eng_f]
    pg_all = pr[eng_g]
    stats_f = fit_logz_source_stats(
        [v["h_leg"] for v in pf_all.values()],
        [v["h_deg"] for v in pf_all.values()],
        eta=0.05,
    )
    stats_g = fit_logz_source_stats(
        [v["h_leg"] for v in pg_all.values()],
        [v["h_deg"] for v in pg_all.values()],
        eta=0.05,
    )

    cell_counts = Counter()
    state_counts = Counter()
    slice_counts = Counter()

    for i, rec in enumerate(records):
        pred_f, conf_f = bp[eng_f][i]
        pred_g, conf_g = bp[eng_g][i]
        pred_aux = bp[aux_eng][i][0] if aux_eng in bp else ""
        gt = rec["gt_text"]
        f_ok = int(pred_f == gt)
        g_ok = int(pred_g == gt)
        d_val = (1 - g_ok) - (1 - f_ok)  # +1 reg, -1 prog, 0 tie/double-err
        part = partition_contract_cell(pred_f, pred_g, rec["contract_type"])
        row = {
            **rec,
            "pred_f": pred_f,
            "conf_f": float(conf_f),
            "pred_g": pred_g,
            "conf_g": float(conf_g),
            "pred_aux": pred_aux,
            "f_ok": f_ok,
            "g_ok": g_ok,
            "d_val": d_val,
            "y_reg": int(f_ok == 1 and g_ok == 0),
            "y_prog": int(f_ok == 0 and g_ok == 1),
            "y_double_err": int(f_ok == 0 and g_ok == 0),
            **part,
        }
        all_rows.append(row)
        if part["disagree"]:
            cell_counts[part["cell_str"]] += 1
            slice_counts[rec["structure_slice"]] += 1
            pf = pf_all[str(i)]
            pg = pg_all[str(i)]
            # Independent natural Type-1 / Type-2 / SH diagnosis (Hu et al. TOSEM 2025: GT + softmax conf >= 0.85)
            if row["y_reg"]:
                state = "reg_new_highconf_sh" if conf_g >= 0.85 else "reg_new_lowconf"
            elif row["y_prog"]:
                state = "prog_old_highconf_sh" if conf_f >= 0.85 else "prog_old_lowconf"
            else:
                state = "double_error"
            state_counts[state] += 1
            row["natural_state"] = state
            row["h_f_leg"] = pf["h_leg"]
            row["h_f_deg"] = pf["h_deg"]
            row["h_g_leg"] = pg["h_leg"]
            row["h_g_deg"] = pg["h_deg"]
            row["sd_vgs_ratio"] = sd_vgs_ratio_score(pf["h_leg"], pf["h_deg"], pg["h_leg"], pg["h_deg"], eta=0.05)
            row["sd_vgs_logz"] = sd_vgs_logz_score(pf["h_leg"], pf["h_deg"], pg["h_leg"], pg["h_deg"], stats_f, stats_g)
            row["decision_3way"] = classify_sd_vgs_3way(row["sd_vgs_ratio"], pf["h_leg"], pg["h_leg"])
            dis_rows.append(row)

    # Evaluate all ranking methods on dis_rows
    y_reg = [r["y_reg"] for r in dis_rows]
    doc_ids = [r["doc_id"] for r in dis_rows]
    is_old_sh = [1 if r["natural_state"] == "prog_old_highconf_sh" else 0 for r in dis_rows]
    is_new_sh = [1 if r["natural_state"] == "reg_new_highconf_sh" else 0 for r in dis_rows]
    sev_w = [4.0 if r["stratum"] == "critical_id" else 1.0 for r in dis_rows]

    scores_map: Dict[str, List[float]] = {
        "SD-VGS-Ratio (V2, 0-param ZS)": [r["sd_vgs_ratio"] for r in dis_rows],
        "SD-VGS-LogZ (V2, Src-Std ZS)": [r["sd_vgs_logz"] for r in dis_rows],
        "SD-VGS-Ratio + Contract-Prior": [
            r["sd_vgs_ratio"] + (1.5 if r["cell"] == (1, 0) else (-1.5 if r["cell"] in ((0, 1), (0, 0)) else 0.0))
            for r in dis_rows
        ],
        "V1 Asymmetric S_BP": v1_asymmetric_s_bp_scores(
            [r["h_f_leg"] for r in dis_rows],
            [r["h_f_deg"] for r in dis_rows],
            [r["h_g_leg"] for r in dis_rows],
        ),
        "Naive Perturbation (J-CODH)": naive_perturbation_scores(
            [r["h_f_leg"] for r in dis_rows],
            [r["h_g_leg"] for r in dis_rows],
        ),
        "ECDF-Only Perturbation": ecdf_only_scores(
            [r["h_f_leg"] for r in dis_rows],
            [r["h_g_leg"] for r in dis_rows],
            [r["h_f_leg"] for r in dis_rows],
            [r["h_g_leg"] for r in dis_rows],
        ),
        "Word-Level T-Scaling (Slossberg 2022)": word_temp_scaling_scores(
            [r["conf_f"] for r in dis_rows],
            [r["conf_g"] for r in dis_rows],
            temp_f,
            temp_g,
        ),
        "Raw Conf Diff": raw_conf_diff_scores([r["conf_f"] for r in dis_rows], [r["conf_g"] for r in dis_rows]),
        "MaxP (1 - conf_g)": maxp_scores([r["conf_g"] for r in dis_rows]),
        "DeepGini (Feng 2020)": deepgini_scores([r["conf_g"] for r in dis_rows], [r["conf_f"] for r in dis_rows]),
        "Token Entropy": token_entropy_scores([r["conf_g"] for r in dis_rows], [r["conf_f"] for r in dis_rows]),
        "Aux-OCR Proxy (Tesseract)": auxiliary_ocr_proxy_scores(
            [r["pred_f"] for r in dis_rows],
            [r["pred_g"] for r in dis_rows],
            [r["pred_aux"] for r in dis_rows],
        ),
        "Random": random_scores(len(dis_rows), seed=20261216),
    }

    # RiskBlend supervised proxy (2-fold template CV on Dev to avoid in-sample overfit)
    rb_scores = [0.0] * len(dis_rows)
    tmpls = sorted({r["template_id"] for r in dis_rows})
    half = set(tmpls[: len(tmpls) // 2])
    fold_a = [r for r in dis_rows if r["template_id"] in half]
    fold_b = [r for r in dis_rows if r["template_id"] not in half]
    if fold_a and fold_b:
        sa = fit_and_score_riskblend_proxy(fold_b, fold_a)["scores"]
        sb = fit_and_score_riskblend_proxy(fold_a, fold_b)["scores"]
        ia = ib = 0
        for idx_r, r in enumerate(dis_rows):
            if r["template_id"] in half:
                rb_scores[idx_r] = sa[ia]
                ia += 1
            else:
                rb_scores[idx_r] = sb[ib]
                ib += 1
    scores_map["RiskBlend-Adapted [SUPERVISED]"] = rb_scores

    ranking_metrics = {}
    for mname, sc in scores_map.items():
        ranking_metrics[mname] = {
            "ap_raw": round(average_precision_exact(y_reg, sc), 4),
            "std_ap_pi20": round(prevalence_standardized_ap(y_reg, sc, pi_ref=0.20), 4),
            "auroc": round(auroc_exact(y_reg, sc), 4),
            "rec_at_20": round(recall_at_budget(y_reg, sc, 0.20), 4),
            "prec_at_15": round(precision_at_budget(y_reg, sc, 0.15), 4),
            "apfd_c": round(cost_aware_apfd(y_reg, sc, sev_w), 4),
            "old_sh_fpr_20": round(sh_fpr_at_budget(is_old_sh, sc, 0.20), 4),
            "new_sh_rec_20": round(recall_at_budget(is_new_sh, sc, 0.20), 4) if sum(is_new_sh) > 0 else None,
        }

    # Axis-5 Free-Text ONLY slice check (critical gate G-D1 / G-H1!)
    ft_idx = [j for j, r in enumerate(dis_rows) if r["structure_slice"] == "free_text"]
    ft_y = [y_reg[j] for j in ft_idx]
    free_text_metrics = {}
    if ft_idx and 0 < sum(ft_y) < len(ft_y):
        for mname in ("SD-VGS-Ratio (V2, 0-param ZS)", "SD-VGS-LogZ (V2, Src-Std ZS)", "V1 Asymmetric S_BP", "Naive Perturbation (J-CODH)", "Word-Level T-Scaling (Slossberg 2022)", "DeepGini (Feng 2020)"):
            ft_sc = [scores_map[mname][j] for j in ft_idx]
            free_text_metrics[mname] = {
                "n": len(ft_idx),
                "n_reg": sum(ft_y),
                "std_ap_pi20": round(prevalence_standardized_ap(ft_y, ft_sc, 0.20), 4),
                "auroc": round(auroc_exact(ft_y, ft_sc), 4),
            }

    # Document-clustered bootstrap SD for power analysis (SD-VGS-Ratio vs Word T-Scaling & vs V1 S_BP)
    boot_vs_ts = document_clustered_paired_bootstrap(
        doc_ids, y_reg, scores_map["SD-VGS-Ratio (V2, 0-param ZS)"], scores_map["Word-Level T-Scaling (Slossberg 2022)"],
        metric_fn=lambda y, s: prevalence_standardized_ap(y, s, 0.20), n_boot=1000, seed=20261216,
    )
    boot_vs_v1 = document_clustered_paired_bootstrap(
        doc_ids, y_reg, scores_map["SD-VGS-Ratio (V2, 0-param ZS)"], scores_map["V1 Asymmetric S_BP"],
        metric_fn=lambda y, s: prevalence_standardized_ap(y, s, 0.20), n_boot=1000, seed=20261216,
    )
    boot_vs_dg = document_clustered_paired_bootstrap(
        doc_ids, y_reg, scores_map["SD-VGS-Ratio (V2, 0-param ZS)"], scores_map["DeepGini (Feng 2020)"],
        metric_fn=lambda y, s: prevalence_standardized_ap(y, s, 0.20), n_boot=1000, seed=20261216,
    )

    # ABSTAIN effectiveness on Dev
    non_abs = [r for r in dis_rows if r["decision_3way"] != "ABSTAIN"]
    abs_frac = 1.0 - (len(non_abs) / max(1, len(dis_rows)))
    # Error rate on non-abstained LIKELY_REG vs all positive-score predictions
    pred_reg_non_abs = [r for r in non_abs if r["decision_3way"] == "LIKELY_REG"]
    pred_reg_all = [r for r in dis_rows if r["sd_vgs_ratio"] > 0.0]
    prec_non_abs = (sum(r["y_reg"] for r in pred_reg_non_abs) / len(pred_reg_non_abs)) if pred_reg_non_abs else 0.0
    prec_no_abs = (sum(r["y_reg"] for r in pred_reg_all) / len(pred_reg_all)) if pred_reg_all else 0.0

    # Optical separation curve across h_char buckets
    h_buckets = {"<18px": [], "18-28px": [], "28-44px": [], ">=44px": []}
    for r in dis_rows:
        hc = r["h_char"]
        bk = "<18px" if hc < 18 else ("18-28px" if hc < 28 else ("28-44px" if hc < 44 else ">=44px"))
        h_buckets[bk].append((r["h_f_leg"] - r["h_f_deg"], r["h_g_leg"] - r["h_g_deg"], r["h_f_leg"], r["h_f_deg"]))
    h_curve = {}
    for bk, vals in h_buckets.items():
        if vals:
            h_curve[bk] = {
                "n": len(vals),
                "mean_leg_minus_deg_f": round(float(np.mean([v[0] for v in vals])), 4),
                "mean_leg_minus_deg_g": round(float(np.mean([v[1] for v in vals])), 4),
                "mean_h_leg_f": round(float(np.mean([v[2] for v in vals])), 4),
                "mean_h_deg_f": round(float(np.mean([v[3] for v in vals])), 4),
            }

    # ICC / DEFF on disagreement regression indicators
    deff_info = document_clustered_deff(doc_ids, y_reg)

    # CP-AVU vs Stratified DISCERN streaming replay on structured/critical_id stratum (50 random doc-order permutations)
    crit_rows = [r for r in all_rows if r["stratum"] == "critical_id"]
    true_ed_crit = float(np.mean([r["d_val"] for r in crit_rows])) if crit_rows else 0.0
    rho_raw_crit = float(np.mean([r["disagree"] for r in crit_rows])) if crit_rows else 0.0
    rho_res_crit = float(np.mean([r["regression_capable"] for r in crit_rows])) if crit_rows else 0.0
    cell00_frac_of_dis = (
        sum(1 for r in crit_rows if r["prunable_zero_label"]) / max(1, sum(r["disagree"] for r in crit_rows))
    )

    cpavu_replay = {}
    if crit_rows:
        # Audit eta_GT on Dev critical_id ground truth
        eta_audit = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in crit_rows])
        eta_emp = eta_audit["eta_gt_empirical"]
        # Test at eps = max(0.05, true_ed_crit + 0.04) when safe upgrade, else eps = 0.05
        eps_test = 0.05 if true_ed_crit < 0.03 else round(max(0.05, true_ed_crit + 0.04), 3)
        rng = np.random.default_rng(20261216)
        lab_cp, lab_sd, lab_ipw = [], [], []
        safe_cp, safe_sd, t0_cp, t0_sd = 0, 0, 0, 0
        for rep in range(30):
            perm = rng.permutation(len(crit_rows))
            # Allow stream cycling with replacement from empirical pool up to 2500 arrivals to measure stopping distribution
            idx_stream = rng.integers(0, len(crit_rows), size=2500)
            c_cp = CPAVUCertifier(epsilon=eps_test, delta=0.05, eta_gt=eta_emp, two_sided=True)
            c_sd = StratifiedDISCERNCertifier(epsilon=eps_test, delta=0.05, two_sided=True)
            c_ip = IPWStratifiedDISCERNCertifier(epsilon=eps_test, pi_min=0.25, delta=0.05, seed=100 + rep, two_sided=True)
            for idx_s in idx_stream:
                rr = crit_rows[int(idx_s)]
                c_cp.step(rr["disagree"], rr["cell"], lambda d=rr["d_val"]: d)
                c_sd.step(rr["disagree"], lambda d=rr["d_val"]: d)
                c_ip.step(rr["disagree"], 0.25 if rr["cell"] == (0, 0) else 1.0, lambda d=rr["d_val"]: d)
                if c_cp.verdict != "INCONCLUSIVE" and c_sd.verdict != "INCONCLUSIVE" and c_ip.verdict != "INCONCLUSIVE":
                    break
            lab_cp.append(c_cp.n_labels_bought)
            lab_sd.append(c_sd.n_labels_bought)
            lab_ipw.append(c_ip.n_labels_bought)
            safe_cp += int(c_cp.verdict == "SAFE")
            safe_sd += int(c_sd.verdict == "SAFE")
            t0_cp += int(c_cp.certified_by == "tier0_contract_pruned")
            t0_sd += int(c_sd.certified_by == "tier0_vanilla")

        cpavu_replay = {
            "n_crit_fields": len(crit_rows),
            "true_E_D_crit": round(true_ed_crit, 4),
            "rho_raw_crit": round(rho_raw_crit, 4),
            "rho_res_crit": round(rho_res_crit, 4),
            "cell00_share_of_disagreements": round(cell00_frac_of_dis, 4),
            "eta_gt_empirical": round(eta_emp, 5),
            "eta_gt_upper_95": round(eta_audit["eta_gt_upper_95"], 5),
            "eps_tested": eps_test,
            "cpavu_median_labels": float(np.median(lab_cp)),
            "strat_discern_median_labels": float(np.median(lab_sd)),
            "ipw_discern_median_labels": float(np.median(lab_ipw)),
            "label_reduction_vs_strat_discern_pct": round(100.0 * (1.0 - np.median(lab_cp) / max(1.0, np.median(lab_sd))), 2),
            "cpavu_safe_rate": round(safe_cp / 30.0, 3),
            "strat_discern_safe_rate": round(safe_sd / 30.0, 3),
            "cpavu_tier0_rate": round(t0_cp / 30.0, 3),
            "strat_discern_tier0_rate": round(t0_sd / 30.0, 3),
        }

    return {
        "pair": pair_name,
        "f_acc": round(float(np.mean(acc_f_all)), 4),
        "g_acc": round(float(np.mean(acc_g_all)), 4),
        "n_fields_total": len(records),
        "n_fields_dis": len(dis_rows),
        "n_docs_dis": len(set(doc_ids)),
        "n_clips_dis": len({r["clip_id"] for r in dis_rows}),
        "n_templates_dis": len({r["template_id"] for r in dis_rows}),
        "n_reg": sum(y_reg),
        "reg_prevalence_among_dis": round(sum(y_reg) / max(1, len(dis_rows)), 4),
        "cell_counts": dict(cell_counts),
        "structure_slice_counts": dict(slice_counts),
        "natural_state_counts": dict(state_counts),
        "deff_info": {k: round(v, 4) for k, v in deff_info.items()},
        "abstain_summary": {
            "abstain_fraction": round(abs_frac, 4),
            "prec_likely_reg_with_abstain": round(prec_non_abs, 4),
            "prec_positive_without_abstain": round(prec_no_abs, 4),
        },
        "h_char_separation_curve": h_curve,
        "ranking_metrics": ranking_metrics,
        "free_text_only_metrics": free_text_metrics,
        "bootstrap_sd_vgs_vs_word_ts": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_vs_ts.items()},
        "bootstrap_sd_vgs_vs_v1_sbp": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_vs_v1.items()},
        "bootstrap_sd_vgs_vs_deepgini": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in boot_vs_dg.items()},
        "cpavu_dev_replay": cpavu_replay,
    }


def main() -> None:
    print("=== WS-1 STAGE A CORE FEASIBILITY PILOT (eKYC DEV SPLIT ONLY) ===", flush=True)
    ps = json.loads((REPO / "research/data/primary_samples.json").read_text(encoding="utf-8"))
    splits = build_template_disjoint_splits(ps)
    print(f"Template-disjoint split: Dev={len(splits['dev'])}, Cal={len(splits['cal'])}, Confirmation={len(splits['confirmation'])} (UNTOUCHED)", flush=True)

    records, crops = load_split_crops(ps, splits["dev"], max_frames_per_pid_regime=2)
    print(f"Loaded Dev crops: {len(crops)} fields across {len({r['doc_id'] for r in records})} unique frames, {len({r['clip_id'] for r in records})} clips, {len({r['template_id'] for r in records})} templates", flush=True)
    print("  Structure slices:", Counter(r["structure_slice"] for r in records))
    print("  Contract types:", Counter(r["contract_type"] for r in records))
    print("  Quality regimes:", Counter(r["quality_label"] for r in records))

    # Audit eta_GT across ALL Dev ground-truth fields with applicable contracts
    eta_dev_global = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in records])
    print(f"  Global Dev eta_GT audit: {eta_dev_global['n_gt_violations_total']}/{eta_dev_global['n_applicable_total']} (emp={eta_dev_global['eta_gt_empirical']:.5f}, upper95={eta_dev_global['eta_gt_upper_95']:.5f})", flush=True)

    engines = ["rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5"]
    cache_bundle = run_shared_inference_and_probing(records, crops, engines, LOCAL_PILOT)

    pairs = [
        ("T1_pp_v4_to_v5", "rapid_v4", "rapid_v5", "tesseract_v5"),
        ("T1b_pp_v5_to_v6", "rapid_v5", "pp_v6", "tesseract_v5"),
        ("T2_easyocr_to_pp_v5", "easyocr_en_g2", "rapid_v5", "tesseract_v5"),
        ("T2b_easyocr_to_pp_v6", "easyocr_en_g2", "pp_v6", "tesseract_v5"),
    ]
    pair_reports = {}
    for pname, ef, eg, aux in pairs:
        print(f"\n--- Evaluating Dev Pilot Pair: {pname} ({ef} -> {eg}) ---", flush=True)
        rep = evaluate_pilot_pair(pname, ef, eg, aux, records, cache_bundle)
        pair_reports[pname] = rep
        rm = rep["ranking_metrics"]
        print(f"  N_dis={rep['n_fields_dis']} (N_docs_dis={rep['n_docs_dis']}, N_reg={rep['n_reg']}, prev={rep['reg_prevalence_among_dis']:.3f})")
        print(f"  Cells={rep['cell_counts']} | States={rep['natural_state_counts']}")
        print(f"  SD-VGS-Ratio: StdAP={rm['SD-VGS-Ratio (V2, 0-param ZS)']['std_ap_pi20']:.4f} AUROC={rm['SD-VGS-Ratio (V2, 0-param ZS)']['auroc']:.4f} Rec@20={rm['SD-VGS-Ratio (V2, 0-param ZS)']['rec_at_20']:.4f}")
        print(f"  SD-VGS-LogZ : StdAP={rm['SD-VGS-LogZ (V2, Src-Std ZS)']['std_ap_pi20']:.4f} AUROC={rm['SD-VGS-LogZ (V2, Src-Std ZS)']['auroc']:.4f} Rec@20={rm['SD-VGS-LogZ (V2, Src-Std ZS)']['rec_at_20']:.4f}")
        print(f"  V1 S_BP     : StdAP={rm['V1 Asymmetric S_BP']['std_ap_pi20']:.4f} AUROC={rm['V1 Asymmetric S_BP']['auroc']:.4f}")
        print(f"  J-CODH Naive: StdAP={rm['Naive Perturbation (J-CODH)']['std_ap_pi20']:.4f} AUROC={rm['Naive Perturbation (J-CODH)']['auroc']:.4f}")
        print(f"  Word T-Scal : StdAP={rm['Word-Level T-Scaling (Slossberg 2022)']['std_ap_pi20']:.4f} AUROC={rm['Word-Level T-Scaling (Slossberg 2022)']['auroc']:.4f}")
        print(f"  DeepGini    : StdAP={rm['DeepGini (Feng 2020)']['std_ap_pi20']:.4f} AUROC={rm['DeepGini (Feng 2020)']['auroc']:.4f}")
        print(f"  Aux-OCR Tess: StdAP={rm['Aux-OCR Proxy (Tesseract)']['std_ap_pi20']:.4f} AUROC={rm['Aux-OCR Proxy (Tesseract)']['auroc']:.4f}")
        print(f"  RiskBlend[S]: StdAP={rm['RiskBlend-Adapted [SUPERVISED]']['std_ap_pi20']:.4f} AUROC={rm['RiskBlend-Adapted [SUPERVISED]']['auroc']:.4f}")
        if rep["free_text_only_metrics"]:
            ft = rep["free_text_only_metrics"]
            print(f"  FREE-TEXT ONLY (n={ft['SD-VGS-Ratio (V2, 0-param ZS)']['n']}, reg={ft['SD-VGS-Ratio (V2, 0-param ZS)']['n_reg']}): SD-VGS={ft['SD-VGS-Ratio (V2, 0-param ZS)']['std_ap_pi20']:.4f} vs WordTS={ft['Word-Level T-Scaling (Slossberg 2022)']['std_ap_pi20']:.4f} vs DeepGini={ft['DeepGini (Feng 2020)']['std_ap_pi20']:.4f}")
        cp = rep["cpavu_dev_replay"]
        if cp:
            print(f"  CP-AVU vs Strat-DISCERN: med_labels {cp['cpavu_median_labels']:.0f} vs {cp['strat_discern_median_labels']:.0f} ({cp['label_reduction_vs_strat_discern_pct']:+.1f}%) | IPW={cp['ipw_discern_median_labels']:.0f} | T0={cp['cpavu_tier0_rate']:.2f} vs {cp['strat_discern_tier0_rate']:.2f} | cell00_share={cp['cell00_share_of_disagreements']:.3f}")

    # Empirical power analysis using observed doc-clustered bootstrap SDs
    emp_sds = [
        r["bootstrap_sd_vgs_vs_word_ts"]["boot_sd"] * math.sqrt(max(1, r["n_docs_dis"]))
        for r in pair_reports.values()
        if r["bootstrap_sd_vgs_vs_word_ts"]["boot_sd"] > 0
    ]
    med_doc_sd = float(np.median(emp_sds)) if emp_sds else 0.15
    power_table = {
        "empirical_doc_level_sd_est": round(med_doc_sd, 4),
        "n_docs_req_mpies_0.05_holm6": clustered_power_n_docs(0.05, med_doc_sd, alpha=0.05, n_hypotheses_holm=6),
        "n_docs_req_mpies_0.08_holm6": clustered_power_n_docs(0.08, med_doc_sd, alpha=0.05, n_hypotheses_holm=6),
        "n_docs_req_mpies_0.10_holm6": clustered_power_n_docs(0.10, med_doc_sd, alpha=0.05, n_hypotheses_holm=6),
    }

    out = {
        "experiment_id": "ws1_stage_a_pilot_dev_v1",
        "stage": "STAGE_A_EXPLORATORY_DEV_ONLY",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "split_policy": {"dev_templates": len(splits["dev"]), "cal_templates": len(splits["cal"]), "confirmation_templates_untouched": len(splits["confirmation"])},
        "dev_dataset_counts": {
            "n_fields": len(records),
            "n_frames": len({r["doc_id"] for r in records}),
            "n_clips": len({r["clip_id"] for r in records}),
            "structure_slices": dict(Counter(r["structure_slice"] for r in records)),
            "contract_types": dict(Counter(r["contract_type"] for r in records)),
        },
        "eta_gt_dev_audit": eta_dev_global,
        "timings_sec": {"base": cache_bundle["base_timings"], "probes": cache_bundle["probes"].get("timings_sec", {})},
        "empirical_power_analysis": power_table,
        "pairs": pair_reports,
    }
    res_dir = V2_BASE / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    out_path = res_dir / "stage_a_pilot_dev_summary.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # Append to append-only experiment ledger
    rec_dir = V2_BASE / "receipts"
    rec_dir.mkdir(parents=True, exist_ok=True)
    ledger_p = rec_dir / "experiment_ledger.jsonl"
    existing_ids = set()
    if ledger_p.exists():
        existing_ids = {json.loads(ln)["experiment_id"] for ln in ledger_p.read_text(encoding="utf-8").splitlines() if ln.strip()}
    eid = "ws1_stage_a_pilot_dev_v1"
    if eid not in existing_ids:
        with ledger_p.open("a", encoding="utf-8") as lf:
            lf.write(json.dumps({
                "experiment_id": eid,
                "hypothesis_id": "STAGE_A_FEASIBILITY_H1_H2",
                "config_id": "stage_a_default_3leg_3deg_eta005",
                "stage": "EXPLORATORY_DEV",
                "timestamp_utc": out["timestamp_utc"],
                "summary_path": str(out_path.relative_to(REPO)).replace("\\", "/"),
            }) + "\n")
    print(f"\n[DONE] Saved Stage A Pilot summary to {out_path}", flush=True)
    print("Empirical Power Table:", json.dumps(power_table), flush=True)


if __name__ == "__main__":
    main()
