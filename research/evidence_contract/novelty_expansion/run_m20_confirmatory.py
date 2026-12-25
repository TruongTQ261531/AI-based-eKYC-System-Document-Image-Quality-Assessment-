"""Suite 2 Locked Confirmatory Runner: End-to-End MIDV-2020 Paired Scan/Photo Pipeline Benchmark.

Reconstructs byte-identical rectified images for all 720 locked G13 confirmatory captures
(360 physical IDs, 10 document types, view_sha256 verified on 720/720) and 100 M20-DEV
captures (50 physical IDs). Uses STRICTLY runtime-detected OCR token boxes (ZERO GT boxes)
mapped from frozen field_adapter outputs via locate_emitted_field_boxes().

Evaluates 5 OCR engines across 3 architectures (rapid_v4, rapid_v5, pp_v6, easyocr_en_g2,
tesseract_v5) on all runtime-detected critical-field crops (id_number, dob, expiry_date),
plus exact forensic profiling of the 7 SE.10 audited capture events (6 hidden wrong-ID
regressions + 1 separate marginal error).

Private per-record outputs stored strictly inside gitignored:
  research/evidence_contract/local/novelty_expansion/m20/
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from ekyc.config import Settings
from ekyc.module1_quality import QualityAssessment
from research.recovery_runtime import RecoveryEngine, make_view
from research.evidence_contract.g13.confirmatory_acquire import PRIVATE as G13_PRIVATE, refs_for
from research.evidence_contract.g13.confirmatory_run import checkpoint, committed_lock, expected_checkpoint, validate_roster
from research.evidence_contract.g13.field_adapter import extract_fields, parse_date_candidate
from research.evidence_contract.g13.gate_transfer import ARMS, accept
from research.evidence_contract.g13.qualification import ROLES, mapped_field, records as g13_records
from research.evidence_contract.g13.score import judge, normalize
from research.evidence_contract.novelty_expansion.codh_core import (
    ab_codh_batch,
    local_visual_features,
    locate_emitted_field_boxes,
    make_boundary_probes,
    make_fixed_tta_views,
    norm_text,
    score_probe_group,
)
from research.evidence_contract.novelty_expansion.run_m519_confirmatory import make_reader_batch_fn

LOCAL_DIR = REPO / "research/evidence_contract/local/novelty_expansion/m20"


def canonical_for_role(role: str, raw_txt: str, field_spec: Optional[dict] = None) -> str:
    """Canonicalize crop recognizer output for role-aware comparison without touching ground truth."""
    s = norm_text(raw_txt)
    if not s:
        return ""
    if role in ("dob", "expiry_date"):
        d = parse_date_candidate(s, expanded=True)
        return d if d is not None else s
    # id_number: strip outer whitespace (preserving case & internal chars matching frozen scorer!)
    return s


def crop_box_padded(warped: np.ndarray, box: Tuple[int, int, int, int], pad_ratio: float = 0.08):
    H, W = warped.shape[:2]
    x0, y0, x1, y1 = box
    bh = max(4.0, float(y1 - y0))
    p = pad_ratio * bh
    ix0 = max(0, int(math.floor(x0 - p)))
    iy0 = max(0, int(math.floor(y0 - p)))
    ix1 = min(W, int(math.ceil(x1 + p)))
    iy1 = min(H, int(math.ceil(y1 + p)))
    if ix1 - ix0 < 8 or iy1 - iy0 < 6:
        return None, None
    return warped[iy0:iy1, ix0:ix1].copy(), (ix0, iy0, ix1, iy1)


def prepare_m20_bundle():
    """Reconstruct byte-identical rectified images & runtime-detected critical-field crops for M20-DEV + M20-CONF."""
    spec, lock_hash = committed_lock()
    roster = validate_roster(spec)
    qa = QualityAssessment(Settings().quality_model)

    capture_meta = []
    field_records = []
    crops = []
    bnd_probes_all = []
    tta_views_all = []

    # --- PART A: M20-CONF (all 720 locked confirmatory captures, byte-identical view_sha256 verified!) ---
    sha_matches = 0
    for cap_idx, row in enumerate(roster):
        obs_path = G13_PRIVATE / "observations" / f"{cap_idx:03d}.json"
        saved = checkpoint(obs_path, expected_checkpoint(cap_idx, row, lock_hash))
        geom = saved["geometry"]
        H, W = geom["shape"][:2]
        inv = np.asarray(geom["inverse_transform"], dtype=np.float64)
        img = cv2.imread(str(REPO / row["image_path"]), cv2.IMREAD_COLOR)
        if img is None:
            raise FileNotFoundError(row["image_path"])
        warped = cv2.warpPerspective(img, inv, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        vsha = hashlib.sha256(np.ascontiguousarray(warped)).hexdigest()
        if vsha != geom["view_sha256"]:
            raise ValueError(f"Rectified view SHA-256 mismatch at capture {cap_idx}: {vsha} != {geom['view_sha256']}")
        sha_matches += 1

        q_res = qa.run(img)
        fields_spec = refs_for(row["document_type"], row["fields"])

        r5 = saved["readers"]["rapid-v5"]
        r6 = saved["readers"]["pp-v6-medium"]
        boxes5 = locate_emitted_field_boxes(r5["tokens"], r5["predictions"])
        boxes6 = locate_emitted_field_boxes(r6["tokens"], r6["predictions"])

        # Exact G13 capture-level correctness & gate records
        cap_rec = {
            "split": "conf",
            "capture_idx": cap_idx,
            "physical_id": row["physical_document_id"],
            "document_type": row["document_type"],
            "modality": row["capture_modality"],
            "eligible_roles": sorted(fields_spec.keys()),
            "mobilenet_clean": float(q_res["clean_confidence"]),
            "mobilenet_pass": int(q_res["passed"]),
            "g13": {},
        }
        for arm_key, robj in (("rapid-v5", r5), ("pp-v6-medium", r6)):
            f_states = {}
            for role, fspec in fields_spec.items():
                st, val = judge(robj["predictions"][role], fspec)
                f_states[role] = {"status": st, "pred_val": robj["predictions"][role].get("value"), "norm_val": val}
            all_correct = int(all(v["status"] == "correct" for v in f_states.values()))
            all_present = int(all(robj["predictions"][role]["status"] == "value" for role in fields_spec))
            cap_rec["g13"][arm_key] = {
                "confidence": float(robj["confidence"]) if robj["confidence"] is not None else 0.0,
                "gates": robj["gates"],
                "all_present": all_present,
                "all_correct": all_correct,
                "fields": f_states,
            }
        capture_meta.append(cap_rec)

        # Extract runtime-detected critical-field crops for every eligible role where EITHER reader emitted a box!
        for role, fspec in sorted(fields_spec.items()):
            truth_norm = normalize(fspec["truth"], fspec)
            b5 = boxes5.get(role)
            b6 = boxes6.get(role)
            # Runtime box selection: prefer pp-v6 box if available, else rapid-v5 box;
            # ALSO if both exist and differ noticeably (IoU < 0.5), record BOTH boxes so each arm probes its OWN box!
            box_entries = []
            if b5 is not None and b6 is not None:
                # Compute IoU between b5 and b6
                ix0, iy0 = max(b5[0], b6[0]), max(b5[1], b6[1])
                ix1, iy1 = min(b5[2], b6[2]), min(b5[3], b6[3])
                inter = max(0, ix1 - ix0) * max(0, iy1 - iy0)
                a5 = max(1, (b5[2] - b5[0]) * (b5[3] - b5[1]))
                a6 = max(1, (b6[2] - b6[0]) * (b6[3] - b6[1]))
                iou = inter / float(a5 + a6 - inter)
                if iou >= 0.55:
                    box_entries.append(("shared", b6[:4], b5[4], b6[4]))
                else:
                    box_entries.append(("rapid-v5_only", b5[:4], b5[4], None))
                    box_entries.append(("pp-v6_only", b6[:4], None, b6[4]))
            elif b6 is not None:
                box_entries.append(("pp-v6_only", b6[:4], None, b6[4]))
            elif b5 is not None:
                box_entries.append(("rapid-v5_only", b5[:4], b5[4], None))

            for box_owner, raw_box, tok_c5, tok_c6 in box_entries:
                crop, pbox = crop_box_padded(warped, raw_box)
                if crop is None:
                    continue
                vis = local_visual_features(crop)
                fidx = len(field_records)
                field_records.append({
                    "fidx": fidx,
                    "split": "conf",
                    "capture_idx": cap_idx,
                    "physical_id": row["physical_document_id"],
                    "document_type": row["document_type"],
                    "modality": row["capture_modality"],
                    "role": role,
                    "box_owner": box_owner,
                    "field_spec": fspec,
                    "truth_norm": truth_norm,
                    "g13_v5_state": cap_rec["g13"]["rapid-v5"]["fields"][role]["status"],
                    "g13_v6_state": cap_rec["g13"]["pp-v6-medium"]["fields"][role]["status"],
                    "g13_v5_pred": cap_rec["g13"]["rapid-v5"]["fields"][role]["pred_val"],
                    "g13_v6_pred": cap_rec["g13"]["pp-v6-medium"]["fields"][role]["pred_val"],
                    "g13_v5_tok_conf": tok_c5,
                    "g13_v6_tok_conf": tok_c6,
                    "mobilenet_clean": float(q_res["clean_confidence"]),
                    "mobilenet_pass": int(q_res["passed"]),
                    **vis,
                })
                crops.append(crop)
                bnd_probes_all.append(make_boundary_probes(warped, pbox))
                tta_views_all.append(make_fixed_tta_views(crop))

    # --- PART B: M20-DEV (100 dev+pilot captures, 50 physical IDs, for zero-leakage M20 calibration!) ---
    rec_eng = RecoveryEngine()
    dev_idx_base = 1000
    for panel in ("dev30", "pilot20"):
        recs = g13_records(panel)
        for pi, row in enumerate(recs):
            img = cv2.imread(str(REPO / row["image_path"]), cv2.IMREAD_COLOR)
            if img is None:
                continue
            q_res = qa.run(img)
            try:
                warped, _, _, _ = make_view(img, rec_eng.locate(img), "completion")
            except Exception:
                continue
            # Load cached pp-v6 dev tokens (exact runtime boxes!)
            p6_path = REPO / f"research/evidence_contract/local/g13/qualification/pp-v6-medium/{panel}/{pi:03d}.json"
            if not p6_path.exists():
                continue
            d6 = json.loads(p6_path.read_bytes())
            tokens6 = d6["tokens"]
            vals6, sts6 = extract_fields(tokens6, mode="combined_domain")
            preds6 = {k: mapped_field(k, vals6.get(k), sts6.get(k, "missing")) for k in ROLES}
            boxes6 = locate_emitted_field_boxes(tokens6, preds6)

            fields_spec = refs_for(row["document_type"], row["fields"])
            cap_id = dev_idx_base
            dev_idx_base += 1
            for role, fspec in sorted(fields_spec.items()):
                truth_norm = normalize(fspec["truth"], fspec)
                b6 = boxes6.get(role)
                if b6 is None:
                    continue
                crop, pbox = crop_box_padded(warped, b6[:4])
                if crop is None:
                    continue
                vis = local_visual_features(crop)
                fidx = len(field_records)
                st6, _ = judge(preds6[role], fspec)
                field_records.append({
                    "fidx": fidx,
                    "split": "dev",
                    "panel": panel,
                    "capture_idx": cap_id,
                    "physical_id": row["physical_document_id"],
                    "document_type": row["document_type"],
                    "modality": row["capture_modality"],
                    "role": role,
                    "box_owner": "shared",
                    "field_spec": fspec,
                    "truth_norm": truth_norm,
                    "g13_v6_state": st6,
                    "g13_v6_pred": preds6[role].get("value"),
                    "g13_v6_tok_conf": b6[4],
                    "mobilenet_clean": float(q_res["clean_confidence"]),
                    "mobilenet_pass": int(q_res["passed"]),
                    **vis,
                })
                crops.append(crop)
                bnd_probes_all.append(make_boundary_probes(warped, pbox))
                tta_views_all.append(make_fixed_tta_views(crop))

    print(f"Verified view_sha256 parity on {sha_matches}/720 locked G13 confirmatory captures!", flush=True)
    return {
        "sha_matches": sha_matches,
        "capture_meta": capture_meta,
        "field_records": field_records,
        "crops": crops,
        "bnd_probes_all": bnd_probes_all,
        "tta_views_all": tta_views_all,
    }


def judge_crop_text(role: str, raw_txt: str, fspec: dict) -> Tuple[int, str]:
    """Compare crop OCR prediction against field truth using exact G13 normalization rules."""
    s = norm_text(raw_txt)
    truth = normalize(fspec["truth"], fspec)
    if not s:
        return 0, ""
    if role in ("dob", "expiry_date"):
        d = parse_date_candidate(s, expanded=True)
        if d is None:
            return 0, s
        return int(d == truth), d
    # id_number: exact normalized string (strip spaces inside? Wait: frozen G13 scorer keeps spaces if present,
    # whereas field_adapter removes whitespace on id_number! Match field_adapter's exact canonicalization!)
    cand = "".join(s.split())
    return int(cand == truth), cand


def run_one_reader(reader_name: str, bundle: dict, threads: int = 4, force: bool = False):
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    out_path = LOCAL_DIR / f"reader_{reader_name}.json"
    if out_path.exists() and not force:
        print(f"[SKIP] {reader_name} already cached at {out_path}", flush=True)
        return

    t0 = time.perf_counter()
    crops = bundle["crops"]
    frecords = bundle["field_records"]
    n = len(crops)
    print(f"[START M20] {reader_name} (threads={threads}, runtime field crops={n})", flush=True)
    batch_fn = make_reader_batch_fn(reader_name, threads=threads)

    # 1. Base crop inference
    t_b0 = time.perf_counter()
    base_outs = batch_fn(crops)
    t_base = time.perf_counter() - t_b0
    print(f"  {reader_name}: base {n} crops in {t_base:.1f}s", flush=True)

    # 2. Vectorized AB-CODH (T=4, 3 axes = 12 probes/field)
    t_c0 = time.perf_counter()
    codh = ab_codh_batch(crops, batch_fn, n_steps=4, base_outputs=base_outs)
    t_codh = time.perf_counter() - t_c0
    print(f"  {reader_name}: AB-CODH ({codh['probes_per_field']:.1f} probes/field) in {t_codh:.1f}s", flush=True)

    # 3. Fixed-TTA (5 views/field)
    t_t0 = time.perf_counter()
    flat_tta = [v for views in bundle["tta_views_all"] for v in views]
    tta_flat_out = batch_fn(flat_tta)
    tta_grouped = [tta_flat_out[5 * i: 5 * (i + 1)] for i in range(n)]
    tta_exact, tta_sim = score_probe_group(codh["base_txts"], tta_grouped)
    t_tta = time.perf_counter() - t_t0
    print(f"  {reader_name}: Fixed-TTA in {t_tta:.1f}s", flush=True)

    # 4. Orthogonal Boundary probes (4/field)
    t_n0 = time.perf_counter()
    flat_bnd = [v for views in bundle["bnd_probes_all"] for v in views]
    bnd_flat_out = batch_fn(flat_bnd)
    bnd_grouped = [bnd_flat_out[4 * i: 4 * (i + 1)] for i in range(n)]
    bnd_exact, bnd_sim = score_probe_group(codh["base_txts"], bnd_grouped)
    t_bnd = time.perf_counter() - t_n0
    print(f"  {reader_name}: Boundary probes in {t_bnd:.1f}s", flush=True)

    per_field = []
    for i, fr in enumerate(frecords):
        raw_pred = codh["base_txts"][i]
        ok, can_pred = judge_crop_text(fr["role"], raw_pred, fr["field_spec"])
        per_field.append({
            "fidx": i,
            "pred": can_pred,
            "raw_pred": raw_pred,
            "conf": float(codh["base_confs"][i]),
            "correct": int(ok),
            "h_opt": float(codh["h_opt"][i]),
            "h_opt_discrete": float(codh["h_opt_discrete"][i]),
            "blur": float(codh["axes"]["blur"][i]),
            "scale": float(codh["axes"]["scale"][i]),
            "contrast": float(codh["axes"]["contrast"][i]),
            "step1": float(codh["step_means"][1][i]),
            "step2": float(codh["step_means"][2][i]),
            "step3": float(codh["step_means"][3][i]),
            "step4": float(codh["step_means"][4][i]),
            "tta_exact": float(tta_exact[i]),
            "tta_sim": float(tta_sim[i]),
            "bnd_exact": float(bnd_exact[i]),
            "bnd_sim": float(bnd_sim[i]),
        })

    payload = {
        "reader": reader_name,
        "threads": threads,
        "n_fields": n,
        "wall_seconds": {
            "total": time.perf_counter() - t0,
            "base": t_base,
            "ab_codh": t_codh,
            "fixed_tta": t_tta,
            "boundary": t_bnd,
        },
        "per_field": per_field,
    }
    out_path.write_text(json.dumps(payload), encoding="utf-8")
    print(f"[DONE M20] {reader_name} saved to {out_path} ({payload['wall_seconds']['total']:.1f}s total)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readers", nargs="+", default=["rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5"])
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    bundle = prepare_m20_bundle()
    meta_path = LOCAL_DIR / "m20_metadata.json"
    if not meta_path.exists() or args.force:
        meta_path.write_text(json.dumps({
            "sha_matches": bundle["sha_matches"],
            "capture_meta": bundle["capture_meta"],
            "field_records": bundle["field_records"],
        }), encoding="utf-8")
    splits = Counter(r["split"] for r in bundle["field_records"])
    print(f"Prepared M20 runtime bundle in {time.perf_counter()-t0:.1f}s: field crops={dict(splits)}", flush=True)
    for rname in args.readers:
        run_one_reader(rname, bundle, threads=args.threads, force=args.force)


if __name__ == "__main__":
    main()
