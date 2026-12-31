"""P0 Step 2: Checkpointed 2x2 Blur x Crop Factorial Experiment on MIDV-500/2019 Clean Cohort.

Runs locked parameters from p0_pilot_lock.json (calibrated on the 15 disjoint M519-DEV physical IDs)
across all 33 disjoint evaluation physical IDs (6 distinct clips per physical ID = 198 paired fields;
792 primary crops across C00, C10, C01, C11), evaluating:
  - Primary model pair: PP-OCRv6 Small -> PP-OCRv6 Medium (identical 18,710 ordered vocabulary)
  - Secondary model pair: PP-OCRv5 Latin Mobile -> PP-OCRv6 Medium (504 -> 18,710)

Also runs a completely separate partial-clipping sensitivity arm (33 fields, 1 clip/physical ID,
allow_partial_clip=True, shift_x_frac=0.42) saved to p0_partial_clip_records.jsonl so partial
character truncation is never mixed into the primary non-clipping 2x2 analysis.

No raw OCR strings or identity text are persisted to JSONL outputs; all persisted fields are
anonymous numeric metrics, deterministic error categories, and SHA-256 digests.
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Tuple

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "antigravity_factorial" / "src"))
sys.path.insert(0, str(ROOT / "antigravity_delta" / "local"))

import codh_core as core  # noqa: E402
import factorial_core as fc  # noqa: E402

def _env_path(var: str, fallback: str) -> Path:
    return Path(os.environ.get(var, fallback))


# Licensed external asset locations (must be supplied via environment variables when re-running inference)
PRIMARY_SAMPLES = _env_path("RENE_PRIMARY_SAMPLES", "external_assets/primary_samples.json")
IMG_BASE = _env_path("RENE_MIDV_ROOT", "external_assets/midv_images")
M519_META = _env_path("RENE_M519_META", "external_assets/m519_metadata.json")
M519_REUSE_META = _env_path("RENE_M519_REUSE_META", "external_assets/m519_reuse_metadata.json")
MODEL_DIR = _env_path("RENE_MODELS_DIR", "external_assets/models")

PARTIAL_CLIP_SHIFT_X = 0.42
PARTIAL_CLIP_SHIFT_Y = 0.0

_ENGINES = None


def _ctc_stats(p: np.ndarray) -> Tuple[float, float, float, float]:
    ids = p.argmax(1)
    a = p[(ids != 0) & (ids != np.r_[-1, ids[:-1]])].astype(float)
    if not len(a):
        return 1.0, 0.0, 1.0, 0.0
    top = np.partition(a, -2, axis=1)[:, -2:]
    ent = float(-(a * np.log(np.maximum(a, 1e-40))).sum(1).mean() / np.log(p.shape[1]))
    margin = float((top[:, 1] - top[:, 0]).mean())
    gini = float(1.0 - (a * a).sum(1).mean())
    least = float(top[:, 1].min())
    return ent, margin, gini, least


def _init_worker(mdir_str: str) -> None:
    global _ENGINES
    cv2.setNumThreads(1)
    from rapidocr_onnxruntime import RapidOCR
    mdir = Path(mdir_str)
    rec_v5 = RapidOCR(
        rec_model_path=str(mdir / "v5.onnx"),
        rec_batch_num=1,
        intra_op_num_threads=1,
        inter_op_num_threads=1,
    ).text_rec
    rec_s = RapidOCR(
        rec_model_path=str(mdir / "inference.onnx"),
        rec_keys_path=str(mdir / "small.txt"),
        rec_batch_num=1,
        intra_op_num_threads=1,
        inter_op_num_threads=1,
        rec_img_shape=[3, 48, 320],
    ).text_rec
    rec_m = RapidOCR(
        rec_model_path=str(mdir / "med.onnx"),
        rec_keys_path=str(mdir / "keys.txt"),
        rec_batch_num=1,
        intra_op_num_threads=1,
        inter_op_num_threads=1,
        rec_img_shape=[3, 48, 320],
    ).text_rec
    assert rec_s.postprocess_op.character == rec_m.postprocess_op.character
    assert len(rec_s.postprocess_op.character) == 18710
    assert len(rec_v5.postprocess_op.character) == 504
    _ENGINES = {"v5": rec_v5, "small": rec_s, "medium": rec_m}


def _infer_full(rec, crop: np.ndarray, truth: str) -> Tuple[str, Dict[str, Any]]:
    """Run pinned single-crop OCR + CTC token statistics + exact null-anchored T2/T4."""
    x = rec.resize_norm_img(crop, max(320.0 / 48.0, crop.shape[1] / crop.shape[0]))
    p = rec.session(x[None].astype("float32"))[0]
    raw, c = rec.postprocess_op(p)[0]
    txt = core.norm_text(raw)
    conf = float(c) if txt else 0.0
    ent, margin, gini, least = _ctc_stats(p[0])

    probe_calls = 0

    def batch_fn(imgs):
        nonlocal probe_calls
        probe_calls += len(imgs)
        return [(core.norm_text(t), float(sc) if core.norm_text(t) else 0.0) for t, sc in rec(imgs)[0]]

    null_out = batch_fn([core.make_null_canvas(crop)])
    raw_h = core.ab_codh_batch([crop], batch_fn, n_steps=4, base_outputs=[(txt, conf)])
    t2_val, _, fp_flag = core.null_anchor_scores([txt], null_out, raw_h["step_means"][2])
    t4_val, _, _ = core.null_anchor_scores([txt], null_out, raw_h["h_opt"])

    metrics = {
        "ok": int(txt == truth),
        "cer": fc.cer(truth, txt),
        "empty": int(not txt),
        "error_type": fc.classify_error_type(truth, txt),
        "pred_len": len(txt),
        "len_diff": len(txt) - len(truth),
        "conf": conf,
        "entropy": ent,
        "margin": margin,
        "gini": gini,
        "minimum": least,
        "t2": float(t2_val[0]),
        "t4": float(t4_val[0]),
        "t4_raw": float(raw_h["h_opt"][0]),
        "null_fixed_point": int(fp_flag[0]),
        "ocr_calls_total": int(1 + probe_calls),
        "ocr_calls_extra": int(probe_calls),
    }
    return txt, metrics


def _pair_metrics(old_txt: str, new_txt: str, old_ok: int, new_ok: int) -> Dict[str, Any]:
    disagree = int(old_txt != new_txt)
    regression = int(old_ok == 1 and new_ok == 0)
    recovery = int(old_ok == 0 and new_ok == 1)
    double_failure = int(disagree == 1 and old_ok == 0 and new_ok == 0)
    assert not (regression and not disagree)
    assert not (recovery and not disagree)
    return {
        "disagree": disagree,
        "regression": regression,
        "recovery": recovery,
        "double_failure": double_failure,
        "both_correct": int(old_ok == 1 and new_ok == 1),
        "inter_model_edit_dist": int(core.edit_distance(old_txt, new_txt)),
    }


def _run_field_primary(task: Dict[str, Any]) -> Dict[str, Any]:
    im_bytes = Path(task["img_path"]).read_bytes()
    img_sha = fc.sha256_bytes(im_bytes)
    im = cv2.imdecode(np.frombuffer(im_bytes, np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    q = np.asarray(task["quad"], dtype=np.float32)
    truth = task["truth"]
    params = task["params"]

    fc_out = fc.build_factorial_crops(
        im,
        q,
        pad_frac=params["pad_frac"],
        blur_sigma_frac=params["blur_sigma_frac"],
        shift_x_frac=params["shift_x_frac"],
        shift_y_frac=params["shift_y_frac"],
        allow_partial_clip=False,
    )
    assert fc_out["geometry"]["target_fully_inside"] is True
    assert fc_out["geometry"]["all_in_frame"] is True

    cond_results: Dict[str, Any] = {}
    c00_texts: Dict[str, str] = {}

    for cond in fc.CONDITIONS:
        crop = fc_out["crops"][cond]
        texts: Dict[str, str] = {}
        readers: Dict[str, Any] = {}
        for rname in ("v5", "small", "medium"):
            txt, met = _infer_full(_ENGINES[rname], crop, truth)
            texts[rname] = txt
            if cond == "C00":
                c00_texts[rname] = txt
            met["changed_from_C00"] = int(txt != c00_texts[rname])
            met["edit_dist_from_C00"] = int(core.edit_distance(c00_texts[rname], txt))
            readers[rname] = met

        pairs = {
            "small_to_medium": _pair_metrics(texts["small"], texts["medium"], readers["small"]["ok"], readers["medium"]["ok"]),
            "v5_to_medium": _pair_metrics(texts["v5"], texts["medium"], readers["v5"]["ok"], readers["medium"]["ok"]),
        }
        cond_results[cond] = {
            "visual": fc_out["visual_metrics"][cond],
            "readers": readers,
            "pairs": pairs,
        }

    return {
        "field_id": task["field_id"],
        "physical_id": task["physical_id"],
        "source": task["source"],
        "clip": task["clip"],
        "uid_hash": fc.sha256_bytes(task["uid"].encode())[:16],
        "field_key": task["field_key"],
        "ref_len": len(truth),
        "ref_is_ascii": int(truth.isascii()),
        "image_sha256": img_sha,
        "overlap": task["overlap"],
        "geometry": fc_out["geometry"],
        "conditions": cond_results,
    }


def _run_field_partial_clip(task: Dict[str, Any]) -> Dict[str, Any]:
    """Separate partial-clipping sensitivity arm (shift_x_frac=0.42 > pad_frac=0.25)."""
    im_bytes = Path(task["img_path"]).read_bytes()
    im = cv2.imdecode(np.frombuffer(im_bytes, np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    q = np.asarray(task["quad"], dtype=np.float32)
    truth = task["truth"]
    params = task["params"]

    fc_out = fc.build_factorial_crops(
        im,
        q,
        pad_frac=params["pad_frac"],
        blur_sigma_frac=params["blur_sigma_frac"],
        shift_x_frac=PARTIAL_CLIP_SHIFT_X,
        shift_y_frac=PARTIAL_CLIP_SHIFT_Y,
        allow_partial_clip=True,
    )
    cond_results: Dict[str, Any] = {}
    for cond, label in (("C01", "C01_clip"), ("C11", "C11_clip")):
        crop = fc_out["crops"][cond]
        texts, readers = {}, {}
        for rname in ("v5", "small", "medium"):
            txt, met = _infer_full(_ENGINES[rname], crop, truth)
            texts[rname] = txt
            readers[rname] = met
        cond_results[label] = {
            "visual": fc_out["visual_metrics"][cond],
            "readers": readers,
            "pairs": {
                "small_to_medium": _pair_metrics(texts["small"], texts["medium"], readers["small"]["ok"], readers["medium"]["ok"]),
                "v5_to_medium": _pair_metrics(texts["v5"], texts["medium"], readers["v5"]["ok"], readers["medium"]["ok"]),
            },
        }
    return {
        "field_id": task["field_id"],
        "physical_id": task["physical_id"],
        "clip": task["clip"],
        "geometry": fc_out["geometry"],
        "conditions": cond_results,
    }


def build_locked_test_roster(params: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Pre-OCR deterministic selection of 198 paired fields (33 active physical IDs x 6 distinct clips)."""
    m519 = json.loads(M519_META.read_bytes())
    prosp = json.loads(M519_REUSE_META.read_bytes())
    dev_pids = set(int(x) for x in m519["dev_pids"])
    active_pids = sorted(int(x) for x in prosp["active_pids"])
    assert not (dev_pids & set(active_pids)), "Pilot and test physical IDs must be strictly disjoint"

    test_uids = {r["uid"] for r in m519["records"] if r.get("split") != "dev"}
    reuse_uids = {r["uid"] for r in prosp["records"]}
    test_clips = {u.rsplit("_", 1)[0] for u in test_uids}
    reuse_clips = {u.rsplit("_", 1)[0] for u in reuse_uids}

    ps = json.loads(PRIMARY_SAMPLES.read_bytes())
    pad_frac = float(params["pad_frac"])
    blur_frac = float(params["blur_sigma_frac"])
    sx = float(params["shift_x_frac"])
    sy = float(params["shift_y_frac"])

    by_pid_clip: Dict[Tuple[int, str], List[Tuple[int, str, Dict[str, Any]]]] = collections.defaultdict(list)
    for r in ps:
        pid = int(r["physical_id"])
        if pid not in active_pids or r.get("quality_label") != "Clean":
            continue
        img_p = IMG_BASE / r["relative_path"]
        if not img_p.exists():
            continue
        im_w, im_h = int(r["width"]), int(r["height"])
        clip = r["uid"].rsplit("_", 1)[0]
        for f in r.get("fields", []):
            txt = core.norm_text(f.get("text", ""))
            if not (4 <= len(txt) <= 24 and any(ch.isdigit() for ch in txt)):
                continue
            q = np.asarray(f["quad"], dtype=np.float32)
            if q.shape != (4, 2) or not cv2.isContourConvex(q):
                continue
            w, h = fc.quad_dimensions(q)
            if w < 20 or h < 12:
                continue
            # Conservative geometric margin ensuring C00 and C01 corners stay strictly inside image
            p_px = int(round(h * pad_frac))
            dx_px = int(round(h * sx))
            dy_px = int(round(h * sy))
            max_m = max(p_px + abs(dx_px), p_px + abs(dy_px)) + 8
            if not ((q[:, 0] >= max_m).all() and (q[:, 1] >= max_m).all() and (q[:, 0] <= im_w - max_m).all() and (q[:, 1] <= im_h - max_m).all()):
                continue
            in_hist_uid = int(r["uid"] in test_uids or r["uid"] in reuse_uids)
            hkey = hashlib.sha256(f"factorial_test_v1|{pid}|{clip}|{r['uid']}|{f['key']}".encode()).hexdigest()
            by_pid_clip[(pid, clip)].append((in_hist_uid, hkey, {
                "physical_id": pid,
                "source": r["source"],
                "clip": clip,
                "uid": r["uid"],
                "field_key": f["key"],
                "img_path": str(img_p),
                "quad": f["quad"],
                "truth": txt,
                "overlap": {
                    "in_pilot_dev_pid": False,
                    "in_m519_test_uid": bool(r["uid"] in test_uids),
                    "in_m519_reuse_uid": bool(r["uid"] in reuse_uids),
                    "in_m519_test_clip": bool(clip in test_clips),
                    "in_m519_reuse_clip": bool(clip in reuse_clips),
                },
                "params": params,
            }))

    tasks: List[Dict[str, Any]] = []
    fid = 0
    for pid in active_pids:
        clips = sorted([c for (p, c) in by_pid_clip if p == pid])
        for c in clips:
            cands = sorted(by_pid_clip[(pid, c)], key=lambda x: (x[0], x[1]))
            chosen = dict(cands[0][2])
            chosen["field_id"] = fid
            tasks.append(chosen)
            fid += 1

    meta = {
        "n_fields": len(tasks),
        "n_physical_ids": len({t["physical_id"] for t in tasks}),
        "n_distinct_clips": len({(t["physical_id"], t["clip"]) for t in tasks}),
        "sources": dict(collections.Counter(t["source"] for t in tasks)),
        "overlap_summary": {
            "pilot_dev_pid_overlap": 0,
            "m519_test_uid_overlap": sum(t["overlap"]["in_m519_test_uid"] for t in tasks),
            "m519_reuse_uid_overlap": sum(t["overlap"]["in_m519_reuse_uid"] for t in tasks),
            "m519_test_clip_overlap": sum(t["overlap"]["in_m519_test_clip"] for t in tasks),
            "m519_reuse_clip_overlap": sum(t["overlap"]["in_m519_reuse_clip"] for t in tasks),
        },
        "locked_parameters": params,
    }
    return tasks, meta


def main() -> None:
    data_dir = ROOT / "antigravity_factorial" / "data"
    pilot = json.loads((data_dir / "p0_pilot_lock.json").read_bytes())
    params = pilot["locked_parameters"]

    tasks, roster_meta = build_locked_test_roster(params)
    (data_dir / "p0_roster_meta.json").write_text(json.dumps(roster_meta, indent=2) + "\n", encoding="utf-8")
    print(f"Locked test roster: {roster_meta['n_fields']} paired fields across {roster_meta['n_physical_ids']} physical IDs and {roster_meta['n_distinct_clips']} clips", flush=True)
    print(f"Overlap summary: {roster_meta['overlap_summary']}", flush=True)

    # 1. Primary 2x2 non-clipping factorial (checkpointed JSONL)
    out_jsonl = data_dir / "p0_factorial_records.jsonl"
    done_ids = set()
    if out_jsonl.exists():
        for line in out_jsonl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done_ids.add(int(json.loads(line)["field_id"]))
    pending = [t for t in tasks if t["field_id"] not in done_ids]
    print(f"Primary 2x2 factorial: {len(done_ids)} done, {len(pending)} pending", flush=True)

    t0 = time.perf_counter()
    if pending:
        with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=(str(MODEL_DIR),)) as pool, out_jsonl.open("a", encoding="utf-8") as fh:
            for k, rec in enumerate(pool.map(_run_field_primary, pending), 1):
                fh.write(json.dumps(rec, allow_nan=False, separators=(",", ":")) + "\n")
                fh.flush()
                if k % 18 == 0 or k == len(pending):
                    dt = time.perf_counter() - t0
                    rate = k / max(dt, 1e-6)
                    eta = (len(pending) - k) / max(rate, 1e-6)
                    print(f"  Primary progress: {len(done_ids)+k}/{len(tasks)} ({dt:.1f}s elapsed, ETA {eta:.1f}s)", flush=True)

    # 2. Separate partial-clipping sensitivity arm (1 clip per active physical ID = 33 fields)
    clip_jsonl = data_dir / "p0_partial_clip_records.jsonl"
    clip_done = set()
    if clip_jsonl.exists():
        for line in clip_jsonl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                clip_done.add(int(json.loads(line)["field_id"]))
    seen_pid = set()
    clip_tasks = []
    for t in tasks:
        if t["physical_id"] not in seen_pid:
            seen_pid.add(t["physical_id"])
            if t["field_id"] not in clip_done:
                clip_tasks.append(t)
    print(f"Separate partial-clipping arm: {len(clip_done)} done, {len(clip_tasks)} pending (shift_x={PARTIAL_CLIP_SHIFT_X})", flush=True)
    if clip_tasks:
        with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=(str(MODEL_DIR),)) as pool, clip_jsonl.open("a", encoding="utf-8") as fh:
            for rec in pool.map(_run_field_partial_clip, clip_tasks):
                fh.write(json.dumps(rec, allow_nan=False, separators=(",", ":")) + "\n")
                fh.flush()

    print(f"ALL P0 INFERENCE COMPLETED in {time.perf_counter() - t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
