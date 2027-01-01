"""Optional metadata-only check. No image pixels are decoded or saved."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reviewer_artifact_v12"))
import inputs


def read(p):
    return json.loads(p.read_bytes())


def extract(root):
    test = inputs.roster(root / "test.json")
    doc = read(HERE.parent / "reviewer_artifact_v12/results/doc_scores.json")
    pins = read(HERE.parent / "reviewer_artifact_v12/images.json")
    flags = [
        json.loads(l)[1]
        for l in (HERE.parent / "antigravity_delta/data/width.jsonl")
        .read_text()
        .splitlines()
    ][96:]
    result = []
    for i, (r, d, h, f) in enumerate(zip(test, doc, pins, flags, strict=True)):
        assert i == d["unit"] == r["unit"] and r["template"] == d["template"]
        assert inputs.sha(str(r["scene"]).encode()) == d["scene"]
        path = root / "front" / f"{i:04}.jpg"
        assert inputs.sha(path.read_bytes()) == h
        with Image.open(path) as im:
            assert im.format == "JPEG"
            W, H = im.size
        q = np.float32(
            [
                [float(r["position"][k]["x"]) * W, float(r["position"][k]["y"]) * H]
                for k in ("p1", "p2", "p3", "p4")
            ]
        )
        e = np.linalg.norm(np.roll(q, -1, axis=0) - q, axis=1)
        w, y = [round(max(e[j], e[j + 2])) for j in (0, 1)]
        p = round(0.14 * y)
        assert d["outside"] == bool((q < 0).any() or (q > [W, H]).any())
        assert f == int((w + 2 * p) < 10 * (y + 2 * p))
        result.append([i, w + 2 * p, y + 2 * p])
    assert len(result) == 1800
    (HERE / "dimensions.json").write_text(
        json.dumps(result, separators=(",", ":")) + "\n"
    )
    print(
        "PASS",
        len(result),
        "matched image digests, ordinals, scene/layout, box flags and width indicators",
    )


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
