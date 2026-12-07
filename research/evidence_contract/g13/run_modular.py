"""Offline fixed-panel OCR/GT-quad execution. Run from the research repository root."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

import cv2
import numpy as np
import torch

from ekyc.config import Settings
from ekyc.module1_quality import QualityAssessment
from research.e2e_pipeline import warp_document
from research.layout_kie import extract
from research.recovery_runtime import RecoveryEngine, make_view
from .pilot import prediction, refs, schema

LOCAL = Path("research/evidence_contract/local/g13")
MANIFEST = LOCAL / "captures.jsonl"
READER = "rapid_latin_v5"
LOCK = Path("research/results/recovery_v4/selector_models.json")
MRZ = Path("research/evidence_contract/local/g11_20261206/node_modules/mrz")
MODULE = Path(__file__).parent
CONFIGS = ("predicted", "oracle")


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_once(path, content):
    if path.exists():
        if path.read_text(encoding="utf-8") != content:
            raise ValueError("Prior evidence differs; use a versioned run directory")
        return
    temp = path.with_suffix(".partial")
    temp.write_text(content, encoding="utf-8")
    temp.rename(path)


def mrz_gate(tokens, eligible):
    if not eligible:
        return None
    hits = [t for t in tokens if re.fullmatch(r"[A-Z0-9<]{44}", t["text"])]
    if len(hits) != 2:
        return False
    lines = [t["text"] for t in sorted(hits, key=lambda t: np.mean(t["box"], axis=0)[1])]
    source = """import {readFileSync} from 'node:fs'; import {pathToFileURL} from 'node:url';
const {parse}=await import(pathToFileURL(process.argv[1]));
try { const r=parse(JSON.parse(readFileSync(0,'utf8')), {autocorrect:false});
console.log(r.format==='TD3' && r.valid); } catch { console.log(false); }"""
    result = subprocess.run(["node", "--input-type=module", "-e", source, str((MRZ/"lib/index.js").resolve())],
                            input=json.dumps(lines), capture_output=True, text=True, check=True)
    return result.stdout.strip() == "true"


def observe(engine, img, rec, quality, kind, threshold):
    start = time.perf_counter()
    if kind == "predicted":
        location = engine.locate(img)
        pixels, _, mode, _ = make_view(img, location, "completion")
    else:
        pixels, _ = warp_document(img, np.float32(rec["quad"]))
        mode = "gt_quad"
    tokens = engine.ocr(pixels, READER)["predictions"]
    raw_fields, _, _ = extract(tokens)
    field_specs = refs(rec)
    predictions = {k: prediction(k, raw_fields.get(k), rec["document_type"]) for k in field_specs}
    confidence = float(np.mean([t["confidence"] for t in tokens])) if tokens else 0.0
    eligible = {"mrz_line0", "mrz_line1"} <= {f["author_key"] for f in rec["fields"]}
    gates = dict(quality=bool(quality), confidence=bool(tokens and confidence >= threshold),
                 schema=schema(predictions, field_specs), mrz=mrz_gate(tokens, eligible))
    gates["combined"] = all(g is not False for g in gates.values())
    return dict(predictions=predictions, confidence=confidence, gates=gates, mode=mode,
                reader_geometry_gate_seconds=time.perf_counter()-start,
                raw_fields=raw_fields, tokens=tokens)


def main():
    torch.set_num_threads(2)
    records = [json.loads(line) for line in MANIFEST.read_text(encoding="utf-8-sig").splitlines()]
    selected = json.loads(Path("research/data/midv2020/selection.json").read_text())
    ids = {"midv2020/"+r["code"]+"/"+Path(r["filename"]).stem for r in selected}
    expected = {(k, m) for k in ids for m in ("photo", "scan")}
    if len(ids) != 20 or len(records) != len(expected) or {
        (r["physical_document_id"],r["capture_modality"]) for r in records} != expected:
        raise ValueError("Input differs from the original 20-ID development roster")
    if json.loads((MRZ/"package.json").read_text())["version"] != "5.0.2":
        raise ValueError("Unexpected MRZ version")
    ckpt = Settings().quality_model
    paths = [MANIFEST, LOCK, ckpt, Path(__file__), MODULE/"pilot.py", MODULE/"score.py",
             Path("research/layout_kie.py"), Path("research/recovery_runtime.py"), Path("research/e2e_pipeline.py"),
             Path("research/cache/upstream/latin_PP-OCRv5_rec_mobile.onnx"),
             Path("research/cache/upstream/rapidocr-1.4.4.whl"), Path("research/cache/docaligner/fastvit_sa24.onnx"),
             Path("research/evidence_contract/local/g11_20261206/package-lock.json")]
    signature = hashlib.sha256(json.dumps([digest(p) for p in paths]).encode()).hexdigest()
    out = LOCAL / ("modular_"+signature[:12])
    out.mkdir(parents=True, exist_ok=True)
    write_once(out/"run.json", json.dumps(dict(files={p.name:digest(p) for p in paths}, reader=READER, signature=signature), indent=2))
    quality_engine = QualityAssessment(ckpt)
    engine = RecoveryEngine()
    threshold = json.loads(LOCK.read_text())["review_thresholds"][READER]["fixed_completion"]
    pairs = {method:{} for method in CONFIGS}
    for i, rec in enumerate(records):
        ident, mod = rec["physical_document_id"], rec["capture_modality"]
        image_path = Path(rec["image_path"])
        image_hash = digest(image_path)
        ref_hash = rec.get("image_sha256", rec.get("artifact_sha256"))
        if ref_hash is not None and image_hash != ref_hash:
            raise ValueError("Manifest image hash mismatch")
        img = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Image decode failed")
        start = time.perf_counter()
        quality = quality_engine.run(img)["passed"]
        quality_time = time.perf_counter() - start
        for method in CONFIGS:
            dest = out/f"{i:03d}_{method}.json"
            if dest.exists():
                observation = json.loads(dest.read_text(encoding="utf-8"))
                if observation["image_sha256"] != image_hash:
                    raise ValueError("Cached input differs")
            else:
                observation = observe(engine, img, rec, quality, method, threshold)
                observation.update(image_sha256=image_hash, quality_seconds=quality_time)
                write_once(dest, json.dumps(observation, ensure_ascii=False))
            row = pairs[method].setdefault(ident, dict(physical_document_id=ident, document_type=rec["document_type"],
                                                       split="pilot", fields=refs(rec)))
            if row["fields"] != refs(rec):
                raise ValueError("Conflicting references within one ID")
            row[mod] = {k:observation[k] for k in ("predictions","gates","confidence")}
        print(f"Completed capture {i+1}/{len(records)}", flush=True)
    for method, joined in pairs.items():
        write_once(out/(method+".jsonl"), "".join(json.dumps(r, ensure_ascii=False)+"\n" for r in joined.values()))
    print(out)


if __name__ == "__main__":
    main()
