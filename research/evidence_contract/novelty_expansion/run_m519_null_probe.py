"""Run the 1-query Semantic-Destroying Null-Canvas Falsification probe f(mean(x)*1)
on all 1,100 M519 fields across all 5 OCR readers (reusing cached AB-CODH/TTA/Boundary).

Tests whether Null-Anchored CODH (NA-CODH):
    H_opt^NA(x; f) = NED(f(x), f(mean(x)*1)) * H_opt(x; f)
eliminates the Degenerate Fixed-Point Pathology discovered on M519-DEV for EasyOCR & Tesseract!
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.evidence_contract.novelty_expansion.codh_core import ned, norm_text
from research.evidence_contract.novelty_expansion.run_m519_confirmatory import (
    LOCAL_DIR,
    make_reader_batch_fn,
    prepare_dataset,
)

READERS = ("rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5")


def make_null_canvas(crop: np.ndarray) -> np.ndarray:
    """Zero-information semantic-destroying canvas: flat mean RGB color of the crop (tau -> inf limit)."""
    mean_rgb = np.round(crop.mean(axis=(0, 1), keepdims=True)).astype(np.uint8)
    return np.broadcast_to(mean_rgb, crop.shape).copy()


def main():
    t0 = time.perf_counter()
    bundle = prepare_dataset()
    null_crops = [make_null_canvas(c) for c in bundle["crops"]]
    print(f"Built {len(null_crops)} zero-information null canvases in {time.perf_counter()-t0:.1f}s", flush=True)

    for rname in READERS:
        p = LOCAL_DIR / f"reader_{rname}.json"
        if not p.exists():
            continue
        ts = time.perf_counter()
        payload = json.loads(p.read_bytes())
        batch_fn = make_reader_batch_fn(rname, threads=4)
        null_outs = batch_fn(null_crops)
        dt = time.perf_counter() - ts

        n_fp_exact = 0
        n_fp_soft = 0
        for pf, (ntxt, nconf) in zip(payload["per_field"], null_outs):
            v0 = norm_text(pf["pred"])
            vn = norm_text(ntxt)
            if not v0:
                null_ned = 0.0
                null_exact_fp = 0
            else:
                null_ned = float(ned(v0, vn))
                null_exact_fp = int(v0 == vn)
            n_fp_exact += null_exact_fp
            n_fp_soft += int(bool(v0) and null_ned < 1.0)
            pf["null_pred"] = vn
            pf["null_conf"] = float(nconf)
            pf["null_ned"] = null_ned
            pf["null_exact_fp"] = null_exact_fp
            pf["h_opt_na"] = float(null_ned * pf["h_opt"])
            pf["codh_plus_na"] = float(null_ned * (0.75 * pf["h_opt"] + 0.25 * pf["bnd_sim"]))
            # Also binary null-gate ablation: 0 if exact fixed point else h_opt
            pf["h_opt_null_bin"] = 0.0 if null_exact_fp else float(pf["h_opt"])

        payload["wall_seconds"]["null_probe"] = dt
        p.write_text(json.dumps(payload), encoding="utf-8")
        print(f"  {rname:14s}: null probe ({len(null_crops)} crops) in {dt:.1f}s | exact_fixed_points={n_fp_exact}, soft_overlap={n_fp_soft}", flush=True)

    print(f"Done in {time.perf_counter()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
