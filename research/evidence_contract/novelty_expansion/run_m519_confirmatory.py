"""Suite 1 Locked Confirmatory Runner: MIDV-500 & MIDV-2019 Mobile Degradation Benchmark.

Template-disjoint split (SHA-256 ranked, locked before test execution):
- M519-DEV : 15 templates x 5 capture regimes (Clean, Blur, Dark, Distorted, Cropped) = 75 frames
- M519-TEST: 35 completely UNSEEN templates x 5 regimes = 175 frames

Evaluates 5 OCR recognizers across 3 distinct architecture families:
  1. rapid_v4      (PP-OCRv4 Mobile ONNX)
  2. rapid_v5      (PP-OCRv5 Latin Mobile ONNX)
  3. pp_v6         (PP-OCRv6 Medium SVTR ONNX)
  4. easyocr_en_g2 (EasyOCR English Gen2 ResNet+BiLSTM PyTorch)
  5. tesseract_v5  (Tesseract v5.5.0 LSTM C++)

Saves private per-reader checkpoints under gitignored:
  research/evidence_contract/local/novelty_expansion/m519/
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from ekyc.config import Settings
from ekyc.module1_quality import QualityAssessment
from research.recovery_assets import CACHE, prepare
from research.evidence_contract.g13.confirmatory_acquire import PRIVATE as G13_PRIVATE
from research.evidence_contract.g13.qualification import ASSETS
from research.evidence_contract.novelty_expansion.codh_core import (
    AXES,
    ab_codh_batch,
    local_visual_features,
    make_boundary_probes,
    make_fixed_tta_views,
    norm_text,
    op_blur_raw_px,
    score_probe_group,
    sha256_str,
)

LOCAL_DIR = REPO / "research/evidence_contract/local/novelty_expansion/m519"
TESS_EXE = str((REPO / "research/evidence_contract/local/g13/independent_ocr/bin/tesseract.exe").resolve())
TESS_DATA = str((REPO / "research/evidence_contract/local/g13/independent_ocr/bin/tessdata").resolve())
REGIMES = ("Clean", "Blur", "Dark", "Distorted", "Cropped")


def is_eval_field(txt: str) -> bool:
    s = norm_text(txt)
    return 4 <= len(s) <= 24 and any(ch.isdigit() for ch in s)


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
        return None, None
    p = pad_ratio * bh
    ix0, iy0 = max(0, int(math.floor(x0 - p))), max(0, int(math.floor(y0 - p)))
    ix1, iy1 = min(W, int(math.ceil(x1 + p))), min(H, int(math.ceil(y1 + p)))
    if ix1 - ix0 < 8 or iy1 - iy0 < 6:
        return None, None
    return warped[iy0:iy1, ix0:ix1].copy(), (ix0, iy0, ix1, iy1)


def prepare_dataset():
    """Deterministically build M519-DEV (15 templates) + M519-TEST (35 unseen templates) crops & metadata."""
    ps = json.load(open(REPO / "research/data/primary_samples.json", encoding="utf-8"))
    all_pids = sorted({x["physical_id"] for x in ps})
    ranked = sorted(all_pids, key=lambda pid: sha256_str(f"codh-m519-split-v1/{pid}"))
    dev_pids = set(ranked[:15])
    test_pids = set(ranked[15:])

    by_pid_q = defaultdict(list)
    for x in ps:
        by_pid_q[(x["physical_id"], x.get("quality_label", "Clean"))].append(x)

    qa = QualityAssessment(Settings().quality_model)
    records = []
    crops = []
    bnd_probes_all = []
    tta_views_all = []
    # For H5 controlled box-clipping causal test on clean M519-TEST fields
    clipped_indices = []
    clipped_crops = []
    clipped_bnd_all = []

    for split_name, pids in (("dev", sorted(dev_pids)), ("test", sorted(test_pids))):
        for pid in pids:
            for q in REGIMES:
                cands = sorted(by_pid_q[(pid, q)], key=lambda r: sha256_str(r["uid"]))
                if not cands:
                    continue
                fr = cands[0]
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
                    crop, box = crop_from_quad(warped, M, fld["quad"])
                    if crop is None:
                        continue
                    vis = local_visual_features(crop)
                    idx = len(records)
                    records.append({
                        "idx": idx,
                        "split": split_name,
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
                    bnd_probes_all.append(make_boundary_probes(warped, box))
                    tta_views_all.append(make_fixed_tta_views(crop))

                    # Controlled 18% right-edge truncation fault on first 80 Clean TEST fields (for H5 causal ablation!)
                    if split_name == "test" and q == "Clean" and len(clipped_indices) < 80:
                        ix0, iy0, ix1, iy1 = box
                        cw = ix1 - ix0
                        if cw >= 30:
                            c_ix1 = max(ix0 + 10, ix1 - max(4, int(round(0.18 * cw))))
                            c_box = (ix0, iy0, c_ix1, iy1)
                            clipped_indices.append(idx)
                            clipped_crops.append(warped[iy0:iy1, ix0:c_ix1].copy())
                            clipped_bnd_all.append(make_boundary_probes(warped, c_box))

    return {
        "dev_pids": sorted(dev_pids),
        "test_pids": sorted(test_pids),
        "records": records,
        "crops": crops,
        "bnd_probes_all": bnd_probes_all,
        "tta_views_all": tta_views_all,
        "clipped_indices": clipped_indices,
        "clipped_crops": clipped_crops,
        "clipped_bnd_all": clipped_bnd_all,
    }


def make_reader_batch_fn(reader_name: str, threads: int = 4):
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
            if not v6_keys.exists():
                cfg = yaml.safe_load((ASSETS / "v6_rec.yml").read_bytes())
                v6_keys.write_bytes(("\n".join(cfg["PostProcess"]["character_dict"]) + "\n").encode())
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
            return [(norm_text(t), float(c) if c is not None and math.isfinite(float(c)) else 0.0) for t, c in res]

        return fn

    if reader_name == "easyocr_en_g2":
        import torch
        import easyocr
        from easyocr.recognition import get_text
        from easyocr.easyocr import imgH
        torch.set_num_threads(threads)
        e_dir = (REPO / "models/easyocr").resolve()
        reader = easyocr.Reader(["en"], gpu=False, model_storage_directory=str(e_dir), download_enabled=False, verbose=False)
        ignore_char = "".join(set(reader.character) - set(reader.lang_char))

        def fn(batch_crops: List[np.ndarray]) -> List[Tuple[str, float]]:
            if not batch_crops:
                return []
            # True batched inference via EasyOCR get_text (sorted into aspect-ratio buckets of 64!)
            n_b = len(batch_crops)
            resized = []
            for idx_c, c in enumerate(batch_crops):
                g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY) if c.ndim == 3 else c
                h, w = g.shape[:2]
                ratio = max(0.5, min(12.0, w / max(1.0, float(h))))
                nw = max(16, int(math.ceil(imgH * ratio)))
                rc = cv2.resize(g, (nw, imgH), interpolation=cv2.INTER_CUBIC)
                resized.append((nw, idx_c, rc))
            # Sort by width to minimize padding waste in batches of 32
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
                    txt = norm_text(item[1])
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
                    input=buf.tobytes(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=25,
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
            return norm_text(" ".join(words)), (float(np.mean(confs)) if confs else 0.0)

        def fn(batch_crops: List[np.ndarray]) -> List[Tuple[str, float]]:
            if not batch_crops:
                return []
            with ThreadPoolExecutor(max_workers=threads) as ex:
                return list(ex.map(one, batch_crops))

        return fn

    raise ValueError(f"Unknown reader: {reader_name}")


def run_one_reader(reader_name: str, bundle: dict, threads: int = 4, force: bool = False):
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    out_path = LOCAL_DIR / f"reader_{reader_name}.json"
    if out_path.exists() and not force:
        print(f"[SKIP] {reader_name} already cached at {out_path}", flush=True)
        return

    t0 = time.perf_counter()
    print(f"[START] {reader_name} (threads={threads}, fields={len(bundle['crops'])})", flush=True)
    batch_fn = make_reader_batch_fn(reader_name, threads=threads)
    crops = bundle["crops"]
    n = len(crops)

    # 1. Base inference
    t_b0 = time.perf_counter()
    base_outs = batch_fn(crops)
    t_base = time.perf_counter() - t_b0
    print(f"  {reader_name}: base {n} crops in {t_base:.1f}s", flush=True)

    # 2. Vectorized AB-CODH (4 steps x 3 axes = 12 probes/field)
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
    print(f"  {reader_name}: Fixed-TTA (5 views/field) in {t_tta:.1f}s", flush=True)

    # 4. Orthogonal Boundary probes (4 probes/field)
    t_n0 = time.perf_counter()
    flat_bnd = [v for views in bundle["bnd_probes_all"] for v in views]
    bnd_flat_out = batch_fn(flat_bnd)
    bnd_grouped = [bnd_flat_out[4 * i: 4 * (i + 1)] for i in range(n)]
    bnd_exact, bnd_sim = score_probe_group(codh["base_txts"], bnd_grouped)
    t_bnd = time.perf_counter() - t_n0
    print(f"  {reader_name}: Boundary probes (4/field) in {t_bnd:.1f}s", flush=True)

    # 5. Ablations on TEST subset: (a) raw-pixel unnormalized blur, (b) controlled 18% box-clipping!
    test_idxs = [r["idx"] for r in bundle["records"] if r["split"] == "test"]
    raw_blur_scores = None
    if reader_name in ("rapid_v5", "pp_v6", "tesseract_v5"):
        t_rb0 = time.perf_counter()
        test_crops = [crops[i] for i in test_idxs]
        test_base = [base_outs[i] for i in test_idxs]
        rb = ab_codh_batch(
            test_crops, batch_fn, n_steps=4, axes=("blur",),
            op_map={"blur": op_blur_raw_px}, base_outputs=test_base,
        )
        raw_blur_scores = {int(i): float(v) for i, v in zip(test_idxs, rb["axes"]["blur"])}
        print(f"  {reader_name}: Raw-pixel blur ablation ({len(test_idxs)} test fields) in {time.perf_counter()-t_rb0:.1f}s", flush=True)

    clip_ablation = None
    if reader_name in ("rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5") and bundle["clipped_crops"]:
        t_cl0 = time.perf_counter()
        c_crops = bundle["clipped_crops"]
        c_base = batch_fn(c_crops)
        c_codh = ab_codh_batch(c_crops, batch_fn, n_steps=4, base_outputs=c_base)
        flat_cb = [v for views in bundle["clipped_bnd_all"] for v in views]
        cb_out = batch_fn(flat_cb)
        cb_grp = [cb_out[4 * i: 4 * (i + 1)] for i in range(len(c_crops))]
        cb_ex, cb_sim = score_probe_group(c_codh["base_txts"], cb_grp)
        clip_ablation = []
        for k, orig_idx in enumerate(bundle["clipped_indices"]):
            gt = bundle["records"][orig_idx]["gt"]
            clip_ablation.append({
                "orig_idx": int(orig_idx),
                "orig_pred": codh["base_txts"][orig_idx],
                "orig_correct": int(codh["base_txts"][orig_idx] == gt),
                "orig_h_opt": float(codh["h_opt"][orig_idx]),
                "orig_h_bnd": float(bnd_sim[orig_idx]),
                "clip_pred": c_codh["base_txts"][k],
                "clip_conf": float(c_codh["base_confs"][k]),
                "clip_correct": int(c_codh["base_txts"][k] == gt),
                "clip_h_opt": float(c_codh["h_opt"][k]),
                "clip_h_bnd": float(cb_sim[k]),
                "clip_bnd_exact": float(cb_ex[k]),
            })
        print(f"  {reader_name}: Box-clipping causal ablation ({len(c_crops)} fields) in {time.perf_counter()-t_cl0:.1f}s", flush=True)

    # Assemble compact per-field results
    per_field = []
    for i in range(n):
        gt = bundle["records"][i]["gt"]
        pred = codh["base_txts"][i]
        per_field.append({
            "idx": i,
            "pred": pred,
            "conf": float(codh["base_confs"][i]),
            "correct": int(pred == gt),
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
        "raw_blur_ablation": raw_blur_scores,
        "clip_ablation": clip_ablation,
    }
    out_path.write_text(json.dumps(payload), encoding="utf-8")
    print(f"[DONE] {reader_name} saved to {out_path} ({payload['wall_seconds']['total']:.1f}s total)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readers", nargs="+", default=["rapid_v4", "rapid_v5", "pp_v6", "easyocr_en_g2", "tesseract_v5"])
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    bundle = prepare_dataset()
    meta_path = LOCAL_DIR / "m519_metadata.json"
    if not meta_path.exists() or args.force:
        meta_path.write_text(json.dumps({
            "dev_pids": bundle["dev_pids"],
            "test_pids": bundle["test_pids"],
            "records": bundle["records"],
            "clipped_indices": bundle["clipped_indices"],
        }, indent=2), encoding="utf-8")
    splits = Counter(r["split"] for r in bundle["records"])
    regs = Counter((r["split"], r["quality_label"]) for r in bundle["records"])
    print(f"Prepared M519 bundle in {time.perf_counter()-t0:.1f}s: splits={dict(splits)}, clipped={len(bundle['clipped_indices'])}", flush=True)
    for rname in args.readers:
        run_one_reader(rname, bundle, threads=args.threads, force=args.force)


if __name__ == "__main__":
    main()
