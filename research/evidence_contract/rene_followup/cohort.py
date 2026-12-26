"""Private inputs, provenance checks, executable lock. Paths never enter aggregate tables."""
import hashlib
import importlib.metadata as md
import json
import platform
import re
from pathlib import Path

import cv2
import numpy as np
from ..novelty_expansion.codh_core import norm_text
from .analysis import HERE, ROOT, digest, dumps, require

PROTOCOL = json.loads((HERE / "protocol.json").read_bytes())
MODEL_FILES = ("latin_PP-OCRv5_rec_mobile.onnx", "v6_rec.onnx", "v6_rec.yml")
DETECTOR = "ch_PP-OCRv4_det_infer.onnx"
PIN = "d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9"
IDS = ("template", "document", "clip", "frame")
HASHES = ("sha256", "pixels")
SCOPES = {"new_templates", "new_documents", "timing_only"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pixel_hash(img):
    return sha(str(img.shape).encode() + img.tobytes())


def check_name(s):
    require(isinstance(s, str) and re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,127}", s),
            "expected a canonical lowercase opaque ID")
    return s


def check_record(r):
    for k in IDS:
        check_name(r[k])
    for k in HASHES:
        require(re.fullmatch("[0-9a-f]{64}", r[k]), "missing frame or decoded pixel hash")


def read_image(root, r):
    name = (root / r["image"]).resolve()
    require(name.is_relative_to(root) and name.is_file(), "private image must be under input root")
    data = name.read_bytes()
    require(sha(data) == r["sha256"], "changed frame")
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    require(img is not None and pixel_hash(img) == r["pixels"], "decoded image mismatch")
    return img


def quad(points, shape):
    a = np.array(points, dtype=np.float32)
    require(a.shape == (4, 2) and np.isfinite(a).all() and cv2.isContourConvex(a)
            and cv2.contourArea(a, oriented=True) > 4
            and (a >= 0).all() and (a < [shape[1], shape[0]]).all(), "invalid clockwise quad")
    return a


def audit(root):
    """The history must be rebuilt from private source manifests, never from predictions."""
    root = Path(root).resolve()
    meta = json.loads((root / "study.json").read_bytes())
    scope = meta["scope"]
    require(scope in SCOPES and meta["authorized_mock_data"] is True, "scope or data rights")
    seen = {k: set() for k in IDS+HASHES}
    history = []
    if scope != "timing_only":
        require(meta["history_complete"] is True, "incomplete exposure history")
        history = [json.loads(line) for line in (root / "history.jsonl").read_bytes().splitlines()]
        require(history, "empty exposure history")
        for h in history:
            check_record(h)
            for k in seen:
                seen[k].add(h[k])
    frames = [json.loads(line) for line in (root / "frames.jsonl").read_bytes().splitlines()]
    require(frames, "empty roster")
    unique = {k: set() for k in ("frame",)+HASHES}
    nesting = {"document": {}, "clip": {}}
    clips = set()
    previous = ""
    nfields = 0
    for r in frames:
        check_record(r)
        for k in unique:
            require(r[k] not in unique[k], "duplicate "+k)
            unique[k].add(r[k])
        for k in seen:
            if k != "template" or scope == "new_templates":
                require(r[k] not in seen[k], "prior exposure: "+k)
        if scope != "timing_only":
            require(r["clip"] not in clips, "multiple frames from one clip")
            clips.add(r["clip"])
        require(r["sha256"] > previous, "sort by frame digest")
        previous = r["sha256"]
        for child, parent in (("document", "template"), ("clip", "document")):
            require(nesting[child].setdefault(r[child], r[parent]) == r[parent],
                    "inconsistent "+child+" lineage")
        img = read_image(root, r)
        quad(r["card"], img.shape)
        keys, boxes = set(), set()
        require(r["fields"], "no fields")
        for f in r["fields"]:
            key = check_name(f["key"])
            box = quad(f["quad"], img.shape).tobytes()
            require(key not in keys and box not in boxes, "duplicate field")
            require(not keys or key > max(keys), "sort fields by key")
            keys.add(key)
            boxes.add(box)
            if scope != "timing_only":
                require(f["origin"] in ("official", "blind_adjudication")
                        and f["independent"] is True and isinstance(f["text"], str),
                        "reference must be independent of OCR")
                s = norm_text(f["text"])
                require(4 <= len(s) <= 24 and any(c.isdigit() for c in s), "ineligible reference")
            nfields += 1
    stamps = ["study.json", "frames.jsonl", "provenance.md"]
    if history:
        stamps += ["history.jsonl"]
    require((root/"provenance.md").read_text(encoding="utf-8").strip(), "missing provenance")
    return frames, dict(scope=scope, frames=len(frames), fields=nfields,
                        templates=len({x["template"] for x in frames}),
                        documents=len(nesting["document"]), history_frames=len(history),
                        inputs={p: digest(root / p) for p in stamps})


def fingerprint(root, assets):
    import rapidocr_onnxruntime as rapid
    frames, info = audit(root)
    lock = HERE.parent / "g13/confirmatory_lock.json"
    require(digest(lock) == "e6945488679400b6ae1725fb83a0e09e8a2ae40965e99332ab804f0882fc332e",
            "G13 source lock changed")
    pins = json.loads(lock.read_bytes())["pins"]["assets_sha256"]
    models = {k: digest(assets/k) for k in MODEL_FILES}
    require(all(models[k] == pins[k] for k in models), "incorrect G13 recognition assets")
    package = Path(rapid.__file__).parent
    require(digest(package/"models"/DETECTOR) == PIN, "unexpected detector")
    require(md.version("rapidocr-onnxruntime") == "1.4.4", "RapidOCR version mismatch")
    code = list(HERE.glob("*.py")) + [HERE/"requirements.txt"] + [HERE/"protocol.json", HERE/"PROTOCOL.md",
                                       HERE.parent/"novelty_expansion/codh_core.py"]
    info.update(source={p.relative_to(ROOT).as_posix(): digest(p) for p in code},
                models={**models, DETECTOR: PIN, "config.yaml": digest(package/"config.yaml")},
                python=platform.python_version(), opencv=cv2.__version__,
                versions={k: md.version(k) for k in ("rapidocr-onnxruntime", "numpy", "scipy",
                          "onnxruntime", "PyYAML", "psutil", "pyclipper", "shapely")})
    return frames, info


def seal(path, info):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(dumps(info))
    return digest(path)


def verify(path, expected, current):
    require(digest(path) == expected, "lock digest differs from recorded receipt")
    require(json.loads(path.read_bytes()) == current, "inputs, code, environment or assets changed")
