"""Post-pilot orientation sensitivity on the saved GT-quad arm."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
import torch

from ekyc.module2_homography import order_corners
from research.e2e_pipeline import warp_document
from research.recovery_runtime import RecoveryEngine
from .run_modular import LOCK, MANIFEST, READER, observe, write_once
from .verify_inputs import read, sha


def upright_turns(quad):
    # Starting at a different corner is allowed only for a clockwise cycle.
    ordered = order_corners(quad)
    for turns in range(4):
        if np.array_equal(np.roll(ordered, -turns, axis=0), quad):
            return turns
    raise ValueError("The source annotation does not follow the expected clockwise order")


def author_rectify(image, quad):
    pixels, _ = warp_document(image, quad)
    return np.ascontiguousarray(np.rot90(pixels, upright_turns(quad))), None


def run(saved):
    if read(saved / "run.json")["files"]["captures.jsonl"] != sha(MANIFEST):
        raise ValueError("Original run is from a different pilot")
    records = [json.loads(line) for line in MANIFEST.read_bytes().splitlines()]
    original = saved / "oracle.jsonl"
    rows = {r["physical_document_id"]: r for r in
            (json.loads(line) for line in original.read_bytes().splitlines())}
    paths = [Path(__file__), Path(observe.__code__.co_filename), LOCK, original]
    config = {p.name: sha(p) for p in paths}
    out = saved / ("author_order_" + config[Path(__file__).name][:12])
    out.mkdir(exist_ok=True)
    write_once(out / "config.json", json.dumps(config, sort_keys=True))
    engine = None
    updated = 0
    for i, r in enumerate(records):
        if not upright_turns(np.float32(r["quad"])):
            continue
        path = Path(r["image_path"])
        base = read(saved / f"{i:03d}_oracle.json")
        if sha(path) != r["sha256"] or base["image_sha256"] != r["sha256"]:
            raise ValueError("Oracle sensitivity image hash mismatch")
        dest = out / f"{i:03d}_oracle.json"
        if dest.exists():
            raw = read(dest)
        else:
            if engine is None:
                torch.set_num_threads(2)
                engine = RecoveryEngine()
            pixels = cv2.imread(str(path), cv2.IMREAD_COLOR)
            threshold = read(LOCK)["review_thresholds"][READER]["fixed_completion"]
            raw = observe(engine, pixels, r, base["gates"]["quality"], "oracle", threshold, author_rectify)
            raw.update(image_sha256=r["sha256"], quality_seconds=base["quality_seconds"])
            write_once(dest, json.dumps(raw, ensure_ascii=False))
        if raw["image_sha256"] != r["sha256"]:
            raise ValueError("Oracle sensitivity checkpoint hash mismatch")
        rows[r["physical_document_id"]][r["capture_modality"]] = {
            key: raw[key] for key in ("predictions", "gates", "confidence")
        }
        updated += 1
    write_once(out / "observations.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n"
                                                   for r in rows.values()))
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modular", type=Path)
    run(parser.parse_args().modular)
