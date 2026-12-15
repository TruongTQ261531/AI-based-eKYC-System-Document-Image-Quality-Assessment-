"""Suite 3 (M519-PROSP): 100% Prospective, Pre-Locked Stage G Confirmatory Benchmark.

Samples the SECOND SHA-256-ranked completely untouched frame (cands[1]) per
(template, capture_regime) across the 35 unseen MIDV-500/2019 templates
(33 active templates with eval fields x 5 regimes: Clean, Blur, Dark, Distorted, Cropped).
Zero frame overlap with M519-DEV or M519-TEST!

Prospectively tests ALL Stage G methodological & reviewer-demanded controls:
  1. Binary 1-query Null-Canvas Falsifier (f(mean(x)*1)) vs 0-query flat-crop filter & soft-NED
  2. Adaptive Bisection NA-CODH (T=2 fast 6+1 mode & T=4 full 12+1 mode)
  3. Compute-Matched Fixed Multi-Severity Grids (CFC-style):
       - Grid-6  (tau in {1/3, 2/3} x 3 axes = 6 probes, matching T=2)
       - Grid-12 (tau in {0.25, 0.50, 0.75, 1.0} x 3 axes = 12 probes, matching T=4)
     with lossless exact-input probe caching so shared taus are never run twice
  4. Null-Anchored Fixed-TTA (5+1 probes, fair baseline)
  5. Full 3-way {C->E, E->C, E->E'} Unsupervised Upgrade Triage (J-CODH) & Capability-Drop Circuit-Breaker

Saves private per-reader outputs strictly to gitignored:
  research/evidence_contract/local/novelty_expansion/m519_prosp/
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from ekyc.config import Settings
from ekyc.module1_quality import QualityAssessment
from research.evidence_contract.novelty_expansion.codh_core import (
    AXES,
    OP_FNS,
    local_visual_features,
    make_fixed_tta_views,
    make_null_canvas,
    ned,
    norm_text,
    score_probe_group,
    sha256_str,
)
from research.evidence_contract.novelty_expansion.run_m519_confirmatory import (
    REGIMES,
    crop_from_quad,
    is_eval_field,
    make_reader_batch_fn,
    warp_gt_quad,
)

LOCAL_DIR = REPO / "research/evidence_contract/local/novelty_expansion/m519_prosp"
ALL_READERS = ("rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5")
GRID6_TAUS = (1.0 / 3.0, 2.0 / 3.0)
GRID12_TAUS = (0.25, 0.50, 0.75, 1.00)


def prepare_prospective_dataset():
    """Deterministically build M519-PROSP from cands[1] (strictly disjoint from M519-DEV and M519-TEST)."""
    ps = json.load(open(REPO / "research/data/primary_samples.json", encoding="utf-8"))
    all_pids = sorted({x["physical_id"] for x in ps})
    ranked = sorted(all_pids, key=lambda pid: sha256_str(f"codh-m519-split-v1/{pid}"))
    test_pids = sorted(ranked[15:])

    # Verify zero UID overlap with M519-DEV / M519-TEST!
    m519_meta_path = REPO / "research/evidence_contract/local/novelty_expansion/m519/m519_metadata.json"
    prior_uids = set()
    if m519_meta_path.exists():
        m519_meta = json.loads(m519_meta_path.read_bytes())
        prior_uids = {r["uid"] for r in m519_meta["records"]}

    by_pid_q = defaultdict(list)
    for x in ps:
        by_pid_q[(x["physical_id"], x.get("quality_label", "Clean"))].append(x)

    qa = QualityAssessment(Settings().quality_model)
    records: List[dict] = []
    crops: List[np.ndarray] = []
    tta_views_all: List[List[np.ndarray]] = []
    null_crops_all: List[np.ndarray] = []

    for pid in test_pids:
        for q in REGIMES:
            cands = sorted(by_pid_q[(pid, q)], key=lambda r: sha256_str(r["uid"]))
            if len(cands) < 2:
                continue
            # Strictly select cands[1] (completely unexposed in M519-DEV/TEST!)
            fr = cands[1]
            assert fr["uid"] not in prior_uids, f"Overlap violation: {fr['uid']}"
            img_path = REPO / "full_dataset_original" / fr["relative_path"]
            img = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
            if img is None:
                continue
            q_res = qa.run(img)
            warped, M = warp_gt_quad(img, fr["gt"])
            for fld in fr["fields"]:
                gt_txt = norm_text(fld["text"])
                if not is_eval_field(gt_txt):
                    continue
                crop, _box = crop_from_quad(warped, M, fld["quad"])
                if crop is None:
                    continue
                vis = local_visual_features(crop)
                idx = len(records)
                records.append({
                    "idx": idx,
                    "split": "prosp",
                    "uid": fr["uid"],
                    "source": fr["source"],
                    "pid": pid,
                    "quality_label": q,
                    "field_key": fld["key"],
                    "gt": gt_txt,
                    "mobilenet_clean": float(q_res["clean_confidence"]),
                    "mobilenet_pass": int(q_res["passed"]),
                    **vis,
                })
                crops.append(crop)
                tta_views_all.append(make_fixed_tta_views(crop))
                null_crops_all.append(make_null_canvas(crop))

    return {
        "test_pids": test_pids,
        "active_pids": sorted({r["pid"] for r in records}),
        "records": records,
        "crops": crops,
        "tta_views_all": tta_views_all,
        "null_crops_all": null_crops_all,
    }


def run_reader_prospective(rname: str, bundle: dict, threads: int = 4) -> dict:
    """Run base, 1-query null probe, T=1..4 AB-CODH, compute-matched Grid-6/Grid-12, and Fixed-TTA."""
    t0 = time.perf_counter()
    records = bundle["records"]
    crops = bundle["crops"]
    n = len(records)
    print(f"[START M519-PROSP] {rname} (threads={threads}, fields={n})", flush=True)
    batch_fn = make_reader_batch_fn(rname, threads=threads)

    # 1. Base OCR
    tb = time.perf_counter()
    base_outs = batch_fn(crops)
    t_base = time.perf_counter() - tb
    base_txts = [norm_text(t) for t, _ in base_outs]
    base_confs = [float(c) for _, c in base_outs]
    print(f"  {rname}: base {n} crops in {t_base:.1f}s", flush=True)

    # 2. 1-query Null-Canvas Falsification (before bisection so exact FPs can also be timed!)
    tn = time.perf_counter()
    null_outs = batch_fn(bundle["null_crops_all"])
    t_null = time.perf_counter() - tn
    null_txts = [norm_text(t) for t, _ in null_outs]
    null_exact_fps = [int(bool(b) and b == nt) for b, nt in zip(base_txts, null_txts)]
    null_neds = [0.0 if not b else float(ned(b, nt)) for b, nt in zip(base_txts, null_txts)]
    print(f"  {rname}: null probe in {t_null:.1f}s (exact_fp={sum(null_exact_fps)}, soft={sum(1 for b, nd in zip(base_txts, null_neds) if b and nd < 1.0)})", flush=True)

    # 3. Cached Adaptive Bisection (T=1..4) — cache (i, ax, round(tau, 6)) -> norm_text!
    probe_cache: Dict[Tuple[int, str, float], str] = {}
    tc = time.perf_counter()
    lo = {ax: np.zeros(n, dtype=float) for ax in AXES}
    hi = {ax: np.ones(n, dtype=float) for ax in AXES}
    hi_ned = {ax: np.ones(n, dtype=float) for ax in AXES}
    step_means: Dict[int, np.ndarray] = {}
    for step in range(1, 5):
        batch_imgs = []
        batch_meta = []
        for ax in AXES:
            op = OP_FNS[ax]
            for i in range(n):
                if not base_txts[i]:
                    continue
                mid = 0.5 * (lo[ax][i] + hi[ax][i])
                batch_imgs.append(op(crops[i], mid))
                batch_meta.append((ax, i, mid))
        outs = batch_fn(batch_imgs) if batch_imgs else []
        for (ax, i, mid), (txt, _) in zip(batch_meta, outs):
            vt = norm_text(txt)
            probe_cache[(i, ax, round(mid, 6))] = vt
            if vt == base_txts[i]:
                lo[ax][i] = mid
            else:
                hi[ax][i] = mid
                hi_ned[ax][i] = float(ned(base_txts[i], vt))
        ax_est = {ax: np.where([bool(b) for b in base_txts], lo[ax] + (hi[ax] - lo[ax]) * (1.0 - hi_ned[ax]), 0.0) for ax in AXES}
        step_means[step] = (ax_est["blur"] + ax_est["scale"] + ax_est["contrast"]) / 3.0
    t_codh = time.perf_counter() - tc
    h_opt = step_means[4]
    h_opt_disc = (lo["blur"] + hi["blur"] + lo["scale"] + hi["scale"] + lo["contrast"] + hi["contrast"]) / 6.0
    h_opt_disc = np.where([bool(b) for b in base_txts], h_opt_disc, 0.0)
    print(f"  {rname}: AB-CODH (T=1..4) in {t_codh:.1f}s", flush=True)

    # 4. Compute-Matched Fixed Multi-Severity Grids (Grid-6 & Grid-12, reusing cached taus losslessly!)
    def eval_fixed_grid(taus: Tuple[float, ...]):
        tg = time.perf_counter()
        missing_imgs = []
        missing_meta = []
        for ax in AXES:
            op = OP_FNS[ax]
            for tau in taus:
                rt = round(tau, 6)
                for i in range(n):
                    if not base_txts[i]:
                        continue
                    if (i, ax, rt) not in probe_cache:
                        missing_imgs.append(op(crops[i], tau))
                        missing_meta.append((i, ax, rt))
        if missing_imgs:
            outs = batch_fn(missing_imgs)
            for (i, ax, rt), (txt, _) in zip(missing_meta, outs):
                probe_cache[(i, ax, rt)] = norm_text(txt)
        g_ex = np.zeros(n, dtype=float)
        g_sim = np.zeros(n, dtype=float)
        denom = float(len(AXES) * len(taus))
        for i in range(n):
            v0 = base_txts[i]
            if not v0:
                continue
            ex_sum = sim_sum = 0.0
            for ax in AXES:
                for tau in taus:
                    vt = probe_cache[(i, ax, round(tau, 6))]
                    ex_sum += 1.0 if vt == v0 else 0.0
                    sim_sum += 1.0 - ned(v0, vt)
            g_ex[i] = ex_sum / denom
            g_sim[i] = sim_sum / denom
        return g_ex, g_sim, time.perf_counter() - tg, len(missing_imgs)

    g6_ex, g6_sim, t_g6, n_g6_new = eval_fixed_grid(GRID6_TAUS)
    g12_ex, g12_sim, t_g12, n_g12_new = eval_fixed_grid(GRID12_TAUS)
    print(f"  {rname}: Fixed-Grid6 ({n_g6_new} calls, {t_g6:.1f}s) & Fixed-Grid12 ({n_g12_new} new cached calls, {t_g12:.1f}s)", flush=True)

    # 5. Fixed-TTA (5 views)
    tt = time.perf_counter()
    flat_tta = [v for views in bundle["tta_views_all"] for v in views]
    tta_flat_out = batch_fn(flat_tta)
    tta_grouped = [tta_flat_out[i * 5 : (i + 1) * 5] for i in range(n)]
    tta_ex, tta_sm = score_probe_group(base_txts, tta_grouped)
    t_tta = time.perf_counter() - tt
    print(f"  {rname}: Fixed-TTA in {t_tta:.1f}s", flush=True)

    per_field = []
    for i, rec in enumerate(records):
        nb = 0.0 if null_exact_fps[i] else 1.0
        per_field.append({
            "idx": i,
            "pred": base_txts[i],
            "raw_pred": base_outs[i][0],
            "conf": base_confs[i],
            "correct": int(base_txts[i] == rec["gt"]),
            "null_pred": null_txts[i],
            "null_exact_fp": int(null_exact_fps[i]),
            "null_ned": float(null_neds[i]),
            "h_opt": float(h_opt[i]),
            "h_opt_bin": float(nb * h_opt[i]),
            "h_opt_na": float(null_neds[i] * h_opt[i]),
            "h_opt_discrete": float(h_opt_disc[i]),
            "step1": float(step_means[1][i]),
            "step2": float(step_means[2][i]),
            "step2_bin": float(nb * step_means[2][i]),
            "step3": float(step_means[3][i]),
            "blur": float(lo["blur"][i] + (hi["blur"][i] - lo["blur"][i]) * (1.0 - hi_ned["blur"][i])) if base_txts[i] else 0.0,
            "scale": float(lo["scale"][i] + (hi["scale"][i] - lo["scale"][i]) * (1.0 - hi_ned["scale"][i])) if base_txts[i] else 0.0,
            "contrast": float(lo["contrast"][i] + (hi["contrast"][i] - lo["contrast"][i]) * (1.0 - hi_ned["contrast"][i])) if base_txts[i] else 0.0,
            "grid6_ex": float(g6_ex[i]),
            "grid6_ex_bin": float(nb * g6_ex[i]),
            "grid6_sim": float(g6_sim[i]),
            "grid6_sim_bin": float(nb * g6_sim[i]),
            "grid12_ex": float(g12_ex[i]),
            "grid12_ex_bin": float(nb * g12_ex[i]),
            "grid12_sim": float(g12_sim[i]),
            "grid12_sim_bin": float(nb * g12_sim[i]),
            "tta_exact": float(tta_ex[i]),
            "tta_sim": float(tta_sm[i]),
            "tta_sim_bin": float(nb * tta_sm[i]),
        })

    return {
        "reader": rname,
        "suite": "m519_prosp",
        "n_fields": n,
        "wall_seconds": {
            "base": t_base,
            "null_probe": t_null,
            "ab_codh": t_codh,
            "grid6_new": t_g6,
            "grid12_new": t_g12,
            "fixed_tta": t_tta,
            "total": time.perf_counter() - t0,
        },
        "per_field": per_field,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--readers", nargs="+", default=list(ALL_READERS))
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    bundle = prepare_prospective_dataset()
    print(f"Prepared M519-PROSP in {time.perf_counter()-t0:.1f}s: fields={len(bundle['records'])}, active_templates={len(bundle['active_pids'])}/{len(bundle['test_pids'])}", flush=True)

    meta_path = LOCAL_DIR / "m519_prosp_metadata.json"
    if not meta_path.exists() or args.force:
        tmp_meta = LOCAL_DIR / f"m519_prosp_metadata.{args.readers[0]}.tmp"
        tmp_meta.write_text(
            json.dumps({
                "suite": "m519_prosp",
                "test_pids": bundle["test_pids"],
                "active_pids": bundle["active_pids"],
                "records": bundle["records"],
            }, indent=2),
            encoding="utf-8",
        )
        try:
            tmp_meta.replace(meta_path)
        except OSError:
            tmp_meta.unlink(missing_ok=True)

    for rname in args.readers:
        out_path = LOCAL_DIR / f"reader_{rname}.json"
        if out_path.exists() and not args.force:
            print(f"[SKIP] {rname} already cached at {out_path}", flush=True)
            continue
        res = run_reader_prospective(rname, bundle, threads=args.threads)
        out_path.write_text(json.dumps(res), encoding="utf-8")
        print(f"[DONE M519-PROSP] {rname} saved ({res['wall_seconds']['total']:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
