"""One post-seal, geometry-only oracle crop per triggered number and one correction if vertical."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import tarfile

import cv2
import numpy as np
from PIL import Image, ImageOps

from . import runtime as rt
from .evaluate import Totals, cost, supported, ID


def template_rows(keys):
    # Decode only the requested development objects in the existing VIA header.
    header = Path("research/data/midv2020/template_head.bin")
    selected = {}
    with tarfile.open(header, "r:") as archive:
        for entry in archive:
            if entry.name == "images":
                break
            if not entry.name.endswith(".json"):
                continue
            kind = Path(entry.name).stem
            names = {n for k,n in keys if k == kind}
            if not names:
                continue
            text = archive.extractfile(entry).read().decode("utf-8-sig")
            for m in re.finditer(r'"filename"\s*:\s*"([^"]+)"', text):
                if m[1] in names:
                    start = text.rfind("{", 0, m.start())
                    item, _ = json.JSONDecoder().raw_decode(text, start)
                    rt.check(item["filename"] == m[1], "Template join")
                    selected[kind, m[1]] = item
    return selected


def geometry(rec, item):
    # Reconstruct the development rectangle exactly as v2_acquire.fields_for.
    # Only the author key and geometry are consulted.
    fields = [x for x in rec["fields"] if x["author_key"] == "number"]
    if len(fields) != 1 or "quad" not in fields[0]:
        return None, None
    quad = np.float32(fields[0]["quad"])
    if quad.shape != (4,2) or not np.isfinite(quad).all() or not cv2.isContourConvex(quad):
        return None, None
    width, height = rec["displayed_dimensions"]
    if (quad < 0).any() or (quad > [width,height]).any() or cv2.contourArea(quad) < 4:
        return None, None
    if not item:
        return quad, None
    hits = [r for r in item["regions"] if r["region_attributes"]["field_name"] == "number"]
    if len(hits) != 1:
        return quad, None
    region, = hits
    shape = region["shape_attributes"]
    x,y,w,h = (shape[k] for k in ("x","y","width","height"))
    tw,th = rec["template_dimensions"]
    H = cv2.getPerspectiveTransform(np.float32([[0,0],[tw-1,0],[tw-1,th-1],[0,th-1]]),
                                    np.float32(rec["quad"]))
    projected = cv2.perspectiveTransform(np.float32([[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]]), H)[0]
    rt.check(np.allclose(projected, quad, atol=0.01), "Field polygon differs")
    degrees = int(region["region_attributes"].get("orientation") or 0)
    rt.check(degrees % 360 in (0,90,270), "Unexpected orientation")
    # MIDV describes counterclockwise field rotation. PIL needs its inverse.
    return quad, -degrees % 360


def crop(image, quad):
    sizes = np.linalg.norm(quad - np.roll(quad,-1,axis=0), axis=1)
    width,height = np.maximum(sizes[:2], sizes[2:])
    scale = max(1, 48/min(width,height))
    w,h = round(width*scale),round(height*scale)
    mat = cv2.getPerspectiveTransform(quad, np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]))
    img = cv2.warpPerspective(np.asarray(image), mat, (w,h), flags=cv2.INTER_CUBIC)
    return ImageOps.expand(Image.fromarray(img), border=12, fill="white")


def diagnostic(rows, refs, views, replay=False):
    rt.check((rt.LOCAL/"seal.json").exists(), "Oracle before runtime lock")
    cases = [(r,rec,v) for r,rec,v in zip(rows,refs,views,strict=True) if r["trigger"]]
    lookup = template_rows({(r["kind"],Path(r["path"]).name) for r,_,_ in cases})
    totals, calls = defaultdict(Totals), defaultdict(list)
    for r,rec,vs in cases:
        item = lookup.get((r["kind"],Path(r["path"]).name))
        quad, correction = geometry(rec,item)
        groups = ("all", r["panel"], r["modality"], r["kind"])
        for g in groups:
            totals[g].c.update(dict(cases=1, valid_quad=int(quad is not None),
                                    orientation_known=int(correction is not None),
                                    vertical=int(bool(correction))))
        if quad is None:
            continue
        image = rt.load_image(r)
        rt.check(list(image.size) == rec["displayed_dimensions"], "Oracle dimensions")
        patch = crop(image,quad)
        fp = sha256(patch.tobytes()).hexdigest()
        runs = {}
        for a in ([0,correction] if correction else [0]):
            file = rt.LOCAL / "oracle" / r["panel"] / f"{r['index']:03d}_{a}.json"
            runs[a] = rt.call(patch,7,a,file,fp,replay)
            calls["all"].append(runs[a])
            calls["corrected" if a else "template_axes"].append(runs[a])
        spec = rt.q.dev_refs(rec)[0][ID]
        full_hit = any(supported(v,ID,spec)["span"] for v in vs.values())
        for a, v in runs.items():
            prefix = "corrected" if a else "template_axes"
            hits = supported(v,ID,spec)
            exact_line = any(rt.q.judge(rt.q.mapped_field(ID,t["text"]),spec)[0]=="correct" for t in v["lines"])
            for g in groups:
                totals[g].c[prefix+"_calls"] += 1
                for k,b in dict(**hits, full_line=exact_line, span_missing_full_frame=hits["span"] and not full_hit).items():
                    totals[g].event(prefix+"_"+k,b,r["identity"])
    return dict(results={k:v.out() for k,v in totals.items()}, costs={k:cost(v) for k,v in calls.items()})
