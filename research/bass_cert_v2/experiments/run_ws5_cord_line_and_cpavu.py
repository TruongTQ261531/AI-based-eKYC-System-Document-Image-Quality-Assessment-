"""WS-5 External Receipts (CORD-v2, CC-BY-4.0) Line-Level PP-OCRv4/v5/v6 + Schema-Matched CP-AVU.

Complements the GPU STR/TrOCR transfer on CORD-v2 by evaluating:
  1. Native multi-word line recognizers (`PP-OCRv4 -> PP-OCRv5 -> PP-OCRv6`, Apache-2.0) on all 925
     CORD-v2 test receipt lines (strict zero-shot, 0 target tuning), eliminating single-word STR
     tokenizer mismatch.
  2. External-domain Core 2 `CP-AVU` on schema-matched CORD-v2 numeric price fields (`*.price` / `*.unitprice` /
     `total.total_price` / `sub_total.subtotal_price` / `total.cashprice` / `total.changeprice`), auditing
     `eta_gt` strictly on the official `CORD-v2 validation` split (0 test leakage!).
"""
from __future__ import annotations

import os
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[3]
V2_BASE = REPO / "research" / "bass_cert_v2"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.bass_cert_v2.core.contracts import audit_eta_gt
from research.bass_cert_v2.experiments.run_ws5_nonlatin_and_midv2020_cpu import run_cpu_domain


def _retag_cord_price_schema(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Apply `amount_total` contract strictly to numeric price schema keys (not text labels like `total_etc`)."""
    out = []
    for r in records:
        k = r["field_key"].lower()
        is_price = (
            k.endswith("price")
            or k.endswith("unitprice")
            or k in ("total.total_price", "sub_total.subtotal_price", "sub_total.tax_price", "total.cashprice", "total.changeprice")
        )
        rr = dict(r)
        if is_price:
            rr["structure_slice"] = "structured_no_checksum"
            rr["contract_type"] = "amount_total"
            rr["stratum"] = "critical_id"
        else:
            rr["structure_slice"] = "free_text"
            rr["contract_type"] = "free_text"
            rr["stratum"] = "auxiliary_free_text"
        out.append(rr)
    return out


def main() -> None:
    cfg = json.loads((V2_BASE / "protocol" / "frozen_config.json").read_text(encoding="utf-8"))
    leg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["legible_spec"]]
    deg_spec = [tuple(x) for x in cfg["sd_vgs_v2_spec"]["degraded_spec"]]
    lam_ned = float(cfg["sd_vgs_v2_spec"]["lam_ned"])
    beta = float(cfg["sd_vgs_v2_spec"]["beta"])

    print("=== WS-5 EXTERNAL CORD-v2 (CC-BY-4.0) LINE-LEVEL PP-OCR + SCHEMA-MATCHED CP-AVU ===", flush=True)
    cache_root = Path(os.environ.get("BASS_CERT_CACHE_DIR", str(Path.home() / ".cache" / "bass_cert_v2")))
    exp_dir = cache_root / "datasets" / "cord_v2_exported"
    if (exp_dir / "val_meta.json").exists() and (exp_dir / "test_meta.json").exists():
        val_recs_raw = json.loads((exp_dir / "val_meta.json").read_text(encoding="utf-8"))
        test_recs_raw = json.loads((exp_dir / "test_meta.json").read_text(encoding="utf-8"))
        test_crops = [cv2.imread(str(exp_dir / "test_crops" / f"{i:04d}.png"), cv2.IMREAD_COLOR) for i in range(len(test_recs_raw))]
    else:
        from research.bass_cert_v2.core.datasets_v2 import load_cord_v2_split
        val_recs_raw, _ = load_cord_v2_split(hf_split="validation", max_docs=100, max_fields_per_doc=14)
        test_recs_raw, test_crops = load_cord_v2_split(hf_split="test", max_docs=100, max_fields_per_doc=12)
    val_recs = _retag_cord_price_schema(val_recs_raw)
    val_eta = audit_eta_gt([(r["gt_text"], r["contract_type"]) for r in val_recs])
    print(f"  CORD-v2 Validation price-schema eta_gt (0 test leakage): {val_eta}", flush=True)
    test_recs = _retag_cord_price_schema(test_recs_raw)
    n_price = sum(1 for r in test_recs if r["contract_type"] == "amount_total")
    print(f"  CORD-v2 Test fields: {len(test_recs)} across {len({r['doc_id'] for r in test_recs})} receipts ({n_price} numeric price fields)", flush=True)

    dom_res = run_cpu_domain(
        "cord_v2_line_ppocr", test_recs, test_crops,
        ["rapid_v4", "rapid_v5", "pp_v6"],
        [("T1_cord_pp_v4_to_v5", "rapid_v4", "rapid_v5"), ("T1b_cord_pp_v5_to_v6", "rapid_v5", "pp_v6")],
        leg_spec, deg_spec, lam_ned, beta, dev_eta_audit=val_eta,
    )

    out_p = V2_BASE / "results" / "ws5_nonlatin_and_midv2020_cpu_summary.json"
    res = json.loads(out_p.read_text(encoding="utf-8")) if out_p.exists() else {"domains": {}}
    res["domains"]["cord_v2_line_ppocr"] = dom_res
    res["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    out_p.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[DONE] Updated {out_p} with cord_v2_line_ppocr", flush=True)


if __name__ == "__main__":
    main()
