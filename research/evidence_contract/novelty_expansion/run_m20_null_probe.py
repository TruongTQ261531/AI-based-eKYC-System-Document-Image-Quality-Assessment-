"""Run 1-query Semantic-Destroying Null-Canvas Falsification f(mean(x)*1) on all M20 runtime crops."""
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.evidence_contract.novelty_expansion.codh_core import make_null_canvas, ned, norm_text
from research.evidence_contract.novelty_expansion.run_m20_confirmatory import LOCAL_DIR, prepare_m20_bundle
from research.evidence_contract.novelty_expansion.run_m519_confirmatory import make_reader_batch_fn

READERS = ("rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5")


def main():
    t0 = time.perf_counter()
    bundle = prepare_m20_bundle()
    null_crops = [make_null_canvas(c) for c in bundle["crops"]]
    print(f"Built {len(null_crops)} M20 null canvases in {time.perf_counter()-t0:.1f}s", flush=True)

    for rname in READERS:
        p = LOCAL_DIR / f"reader_{rname}.json"
        if not p.exists():
            print(f"[SKIP] {rname} missing", flush=True)
            continue
        ts = time.perf_counter()
        payload = json.loads(p.read_bytes())
        batch_fn = make_reader_batch_fn(rname, threads=4)
        null_outs = batch_fn(null_crops)
        dt = time.perf_counter() - ts

        n_fp_exact = n_fp_soft = 0
        for pf, (ntxt, nconf) in zip(payload["per_field"], null_outs):
            v0 = norm_text(pf["raw_pred"])
            vn = norm_text(ntxt)
            if not v0:
                null_ned, exact_fp = 0.0, 0
            else:
                null_ned = float(ned(v0, vn))
                exact_fp = int(v0 == vn)
            n_fp_exact += exact_fp
            n_fp_soft += int(bool(v0) and null_ned < 1.0)
            pf["null_pred"] = vn
            pf["null_conf"] = float(nconf)
            pf["null_ned"] = null_ned
            pf["null_exact_fp"] = exact_fp
            pf["h_opt_na"] = float(null_ned * pf["h_opt"])
            pf["codh_plus_na"] = float(null_ned * (0.75 * pf["h_opt"] + 0.25 * pf["bnd_sim"]))
        payload["wall_seconds"]["null_probe"] = dt
        p.write_text(json.dumps(payload), encoding="utf-8")
        print(f"  M20 {rname:14s}: null probe ({len(null_crops)} crops) in {dt:.1f}s | exact_fp={n_fp_exact}, soft={n_fp_soft}", flush=True)


if __name__ == "__main__":
    main()
