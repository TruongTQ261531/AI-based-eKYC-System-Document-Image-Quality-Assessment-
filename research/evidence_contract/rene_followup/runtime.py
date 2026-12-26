"""Mobile detector, recognition, optical probes and single-field CPU timings."""
import math
import platform
import random
import time
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
import psutil
from scipy.optimize import linear_sum_assignment

from ..novelty_expansion.codh_core import ab_codh_batch, make_null_canvas, norm_text, null_anchor_scores
from .analysis import SEED, diagnostics, require, triage
from .cohort import MODEL_FILES, PROTOCOL as P, read_image


def engines(assets, tmp):
    import yaml
    from rapidocr_onnxruntime import RapidOCR
    config = yaml.safe_load((assets/MODEL_FILES[2]).read_bytes())
    keys = tmp/"v6_keys.txt"
    keys.write_bytes(("\n".join(config["PostProcess"]["character_dict"])+"\n").encode())
    readers = []
    for i in range(2):
        args = dict(rec_keys_path=str(keys), rec_img_shape=[3, 48, 320]) if i else {}
        reader = RapidOCR(rec_model_path=str(assets/MODEL_FILES[i]), rec_batch_num=1,
                          intra_op_num_threads=P["intra_threads"],
                          inter_op_num_threads=P["inter_threads"], **args)
        for session in (reader.text_rec.session.session, reader.text_det.infer.session):
            opts = session.get_session_options()
            require(session.get_providers() == ["CPUExecutionProvider"]
                    and opts.intra_op_num_threads == P["intra_threads"]
                    and opts.inter_op_num_threads == P["inter_threads"], "wrong runtime settings")
        readers.append(reader)
    return readers


def predict(engine, crops, steps=4):
    if not crops:
        return []

    def batch(images):
        items, _ = engine.text_rec(images)
        require(len(items) == len(images), "missing recognizer output")
        out = []
        for text, conf in items:
            text = norm_text(text)
            conf = float(conf) if text else 0.
            require(math.isfinite(conf) and 0 <= conf <= 1, "invalid confidence")
            out.append((text, conf))
        return out

    base = batch(crops)
    if not steps:
        return [(t, c, None) for t, c in base]
    null = batch([make_null_canvas(c) for c in crops])
    raw = ab_codh_batch(crops, batch, n_steps=steps, base_outputs=base)
    h, _, _ = null_anchor_scores(raw["base_txts"], null, raw["h_opt"])
    require(np.isfinite(h).all(), "invalid probe")
    return [(t, c, float(v)) for (t, c), v in zip(base, h)]


def reference_crops(image, frame):
    """Same card warp and 14% field padding as run_m519_confirmatory, fail on invalid crops."""
    a = np.float32(frame["card"])
    sides = np.linalg.norm(a - np.roll(a, -1, axis=0), axis=1)
    w = max(320, round(float(max(sides[::2]))))
    h = max(200, round(float(max(sides[1::2]))))
    scale = 1000.0/max(w, h)
    w, h = max(160, round(w*scale)), max(100, round(h*scale))
    m = cv2.getPerspectiveTransform(a, np.float32([[0, 0], [w-1, 0], [w-1, h-1], [0, h-1]]))
    warp = cv2.warpPerspective(image, m, (w, h), flags=cv2.INTER_CUBIC)
    crops = []
    for field in frame["fields"]:
        xy = cv2.perspectiveTransform(np.float32([field["quad"]]), m)[0]
        lo, hi = xy.min(axis=0).astype(float), xy.max(axis=0).astype(float)
        pad = .14*max(4., hi[1]-lo[1])
        x, y = np.maximum(0, np.floor(lo-pad)).astype(int)
        x1, y1 = np.minimum([w, h], np.ceil(hi+pad)).astype(int)
        require(x1-x >= 8 and y1-y >= 6, "unusable reference crop")
        crops.append(warp[y:y1, x:x1].copy())
    return crops


def detect(image, readers):
    """No annotations, roles, transcripts or GT-predicted box selection enter inference."""
    boxes, _ = readers[0].text_det(image)
    if boxes is None or not len(boxes):
        return [], [[], []]
    crops = readers[0].get_crop_img_list(image, boxes.copy())
    require(len(crops) == len(boxes), "detector crop count")
    return boxes, [predict(r, crops) for r in readers]


def matches(fields, boxes):
    """Maximum cardinality above IoU threshold, then maximum total IoU."""
    if not len(boxes):
        return {}
    scores = np.zeros((len(fields), len(boxes)))
    for i, field in enumerate(fields):
        a = np.float32(field["quad"])
        for j, b in enumerate(boxes):
            b = np.float32(b)
            inter = max(0., cv2.intersectConvexConvex(a, b)[0])
            scores[i, j] = inter/max(1e-9, cv2.contourArea(a)+cv2.contourArea(b)-inter)
    ok = scores >= P["minimum_box_iou"]
    ii, jj = linear_sum_assignment(ok*(1+min(scores.shape)+scores), maximize=True)
    return {int(i): int(j) for i, j in zip(ii, jj) if ok[i, j]}


def pair(cluster, truth, old, new):
    return dict(cluster=cluster, old_ok=old[0] == truth, new_ok=new[0] == truth,
                diff=old[0] != new[0], old_conf=old[1], new_conf=new[1],
                old_h=old[2], new_h=new[2])


def summary(rows):
    reg = [r for r in rows if r["old_ok"] and not r["new_ok"]]
    return dict(n=len(rows), old_correct=sum(r["old_ok"] for r in rows),
                new_correct=sum(r["new_ok"] for r in rows), regressions=len(reg),
                stable_or_increased=sum(r["new_h"] >= r["old_h"] for r in reg),
                recoveries=sum(r["new_ok"] and not r["old_ok"] for r in rows),
                triage=triage(rows))


def evaluate(root, frames, readers):
    grid = P["candidate_blur_sigma_height"]
    scenarios = {s: [] for s in grid}
    runtime, matched_ref, detected, matched = [], [], 0, 0
    for frame in frames:
        image = read_image(root, frame)
        boxes, outputs = detect(image, readers)
        mapping = matches(frame["fields"], boxes)
        detected += len(boxes)
        matched += len(mapping)
        crops = reference_crops(image, frame)
        old = predict(readers[0], crops)
        for s in grid:
            inputs = crops if not s else [cv2.GaussianBlur(c, (0, 0), max(.3, s*len(c))) for c in crops]
            new = predict(readers[1], inputs)
            for i, field in enumerate(frame["fields"]):
                args = frame["template"], norm_text(field["text"])
                row = pair(*args, old[i], new[i])
                scenarios[s].append(row)
                if s == 0:
                    if i in mapping:
                        matched_ref.append(row)
                        runtime.append(pair(*args, outputs[0][mapping[i]], outputs[1][mapping[i]]))
                    else:
                        runtime.append(pair(*args, ("", 0., 0.), ("", 0., 0.)))
    guard = [diagnostics(rows, "natural" if s == 0 else f"blur_{s:g}") for s, rows in scenarios.items()]
    near = [r for r in guard if r["near"]]
    names = ("conf_decision", "h_decision")
    return dict(reference=summary(scenarios[0]), runtime=summary(runtime),
                reference_on_matched=summary(matched_ref), detections=detected,
                matched=matched, missed=len(runtime)-matched, unmatched_boxes=detected-matched,
                guard=guard, near_count=len(near),
                near_status="observed" if near else "no_near_cases",
                near_decisions={k: dict(Counter(r[k] for r in near)) for k in names})


def cpu_name():
    info = Path("/proc/cpuinfo")
    if info.is_file():
        for line in info.read_text(errors="replace").splitlines():
            if line.startswith("model name"):
                return line.partition(":")[2].strip()
    if platform.system() == "Windows":
        import winreg
        key = r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as h:
            return winreg.QueryValueEx(h, "ProcessorNameString")[0].strip()
    return platform.processor() or "unknown"


def benchmark(root, frames, readers):
    crops = []
    for frame in frames:
        crops.extend(reference_crops(read_image(root, frame), frame))
        if len(crops) >= P["benchmark_fields"]:
            break
    crops = crops[:P["benchmark_fields"]]
    groups = [(i, step) for i in range(2) for step in (0, 2, 4)]
    samples = {key: [] for key in groups}
    for i, step in groups:
        for j in range(P["benchmark_warmup"]):
            predict(readers[i], [crops[j % len(crops)]], step)
    rng = random.Random(SEED)
    for _ in range(P["benchmark_repeats"]):
        for c in crops:
            rng.shuffle(groups)
            for i, step in groups:
                start = time.perf_counter_ns()
                predict(readers[i], [c], step)
                samples[i, step].append((time.perf_counter_ns()-start)/1e6)
    result = []
    for (i, step), times in samples.items():
        result.append(dict(reader=P["readers"][i], steps=step, calls=len(times),
                           p50_ms=float(np.median(times)), p95_ms=float(np.percentile(times, 95)),
                           mean_ms=float(np.mean(times))))
    return dict(fields=len(crops), samples=result, cpu=cpu_name(),
                architecture=platform.machine(), logical_cpus=psutil.cpu_count(),
                physical_cpus=psutil.cpu_count(logical=False), ram_bytes=psutil.virtual_memory().total,
                opencv_threads=cv2.getNumThreads(), intra_threads=P["intra_threads"],
                inter_threads=P["inter_threads"], os=platform.system(), batch=1)
