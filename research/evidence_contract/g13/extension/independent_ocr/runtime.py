"""Independent OCR on pinned exposed captures only. Never decode the reference span here."""
import csv
import io
import json
import os
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from statistics import mean
from time import perf_counter

from PIL import Image, ImageOps

from ... import field_adapter as adapter, qualification as q, qualification_cyrillic as cy
from ...pilot import schema
from ..cross_architecture.preflight import check, metadata, read, PANELS, TYPES
from ..role_assignment.role_assignment_replay import FULL_TYPES, NONVALUE, date_roles, proposals
from . import tesseract_preflight as smoke

HERE = Path(__file__).parent
LOCAL = q.ROOT.parent / "independent_ocr"
BIN = LOCAL / "bin"
EXE = BIN / "tesseract.exe"
PSMS = (6, 11)
ANGLES = (0, 90, 270)
REQ = {k: {"kind": "identifier" if k == "id_number" else "date"} for k in q.ROLES}
PIN = "1e9e38a6ac3b23c37322837d4d2c24ba52c08246"


def save(path, result):
    data = json.dumps(result, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()
    if path.exists():
        check(path.read_bytes() == data, "Changed checkpoint")
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as f:
            f.write(data)


def verify():
    base = "research/evidence_contract/g13"
    subprocess.run(["git", "diff", "--quiet", PIN, "--", base,
                    f":(exclude){base}/extension/independent_ocr/**", "research/*.py",
                    f"{base}/extension/independent_ocr/tesseract_preflight.py"], check=True)
    subprocess.run(["git", "check-ignore", "-q", str(LOCAL / "seal.json")], check=True)
    for p, h in [(LOCAL / "setup.exe", "f3fc4236425b690c8be756f35793f77394ee004be0a6460a440c754d892f68bc"),
                 (EXE, "ccd044d6cf16eaaad151260e1fcc5e3e1504cd1b8644e940b4f7ae3e315dd0d3"),
                 (BIN / "tessdata/eng.traineddata", "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2"),
                 (BIN / "tessdata/rus.traineddata", "e16e5e036cce1d9ec2b00063cf8b54472625b9e14d893a169e2b0dedeb4df225"),
                 (smoke.__file__, "231692d9acba8115860d2bd8d90b34790a9265c73422f186b915da7ddea4f054")]:
        check(q.digest(p) == h, "Asset changed")
    check(smoke.self_test() == 12, "Geometry")
    check(read(LOCAL / "smoke.json")["reader_calls"] == 24, "Missing preflight")


def inputs():
    verify()
    evidence = read(q.HERE / "eac_mt_method_aggregate.json")["evidence"]
    modular = read(q.HERE / "qualification_modular_aggregate.json")
    cyr = read(q.HERE / "qualification_cyrillic_aggregate.json")
    rows, fps, pairs = [], set(), defaultdict(set)
    for panel, n in PANELS.items():
        path, old, count, pin = q.PANELS[panel]
        raw = path.read_bytes()
        roster = [metadata(line) for line in raw.splitlines()]
        check(sha256(raw).hexdigest() == pin and len(roster) == n == count, "Roster")
        pp, fallback = (q.ROOT / arm / panel for arm in ("pp-v6-medium", "cyrillic-fallback"))
        check(read(pp / "run.json") == modular[panel]["pp-v6-medium"]["frozen_run"], "PP lock")
        check(read(fallback / "run.json") == cyr[panel]["config"], "Cyrillic lock")
        chains = {"rapid-v5": sha256(), "pp-v6-medium": sha256()}
        history = []
        for i, rec in enumerate(roster):
            fp, kind, mod, pid = (rec[k] for k in ("sha256", "document_type", "capture_modality", "physical_document_id"))
            check(fp not in fps and q.digest(rec["image_path"]) == fp, "Image mismatch")
            fps.add(fp)
            pairs[pid].add((panel, kind, mod))
            records = []
            for arm, file in zip(chains, (old / f"{i:03d}_predicted.json", pp / f"{i:03d}.json")):
                blob = file.read_bytes()
                chains[arm].update(sha256(blob).digest())
                records.append(json.loads(blob))
            a, b = records
            check(a["image_sha256"] == b["image_sha256"] == fp and a["mode"] == b["geometry"], "Geometry")
            frozen = cy.fields(b["tokens"])
            trigger = frozen["id_number"]["status"] in NONVALUE
            if trigger:
                aux = read(fallback / f"{i:03d}.json")
                check(aux["image_sha256"] == fp and cy.fallback(frozen, aux["tokens"])[0] == frozen, "Old fills")
                history.append(aux["seconds"])
            fills = proposals(b["tokens"], frozen, date_roles(kind), adapter)[0]["extrema"]
            strong = {**frozen, **{k: q.mapped_field(k, v) for k, v in fills.items()}}
            rows.append(dict(panel=panel, index=i, kind=kind, modality=mod, identity=pid,
                             path=rec["image_path"], fp=fp, trigger=trigger, frozen=frozen, strong=strong,
                             quality=a.get("base_gates", a.get("gates"))["quality"]))
        for arm, chain in chains.items():
            check(chain.hexdigest() == evidence[panel][arm]["raw_checkpoint_chain_sha256"], "Checkpoint chain")
        check(len(history) == cyr[panel]["extra_reader_calls"] and
              abs(sum(history) - cyr[panel]["extra_reader_seconds"]) < 1e-7, "Prior calls")
        check(Counter(r["document_type"] for r in roster) == {k: n//10 for k in TYPES}, "Types")
    check(len(pairs) == 50 and all(len(v) == 2 and len({(p,k) for p,k,m in v}) == 1 and
          {m for p,k,m in v} == {"scan","photo"} for v in pairs.values()), "Pairing")
    check(sum(r["trigger"] for r in rows) == 15, "Trigger count")
    return rows


def group(tsv):
    groups = defaultdict(list)
    for r in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["level"] != "5" or not r["text"].strip() or float(r["conf"]) < 0:
            continue
        x, y, w, h = (int(r[k]) for k in ("left", "top", "width", "height"))
        key = tuple(r[k] for k in ("page_num", "block_num", "par_num", "line_num"))
        groups[key].append(dict(text=r["text"], confidence=float(r["conf"])/100,
                                box=[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]))
    lines, words = [], []
    for i, tokens in enumerate(groups.values()):
        words.extend(dict(t, line=i) for t in tokens)
        xs, ys = zip(*(pt for t in tokens for pt in t["box"]))
        x, y, u, v = min(xs), min(ys), max(xs), max(ys)
        lines.append(dict(text=" ".join(t["text"] for t in tokens), confidence=mean(t["confidence"] for t in tokens),
                          box=[[x,y],[u,y],[u,v],[x,v]]))
    return dict(lines=lines, words=words)


def call(im, psm, angle, file, fp, replay=False):
    tag = dict(input_hash=fp, size=list(im.size), psm=psm, angle=angle)
    if file.exists():
        raw = read(file)
        check(raw["tag"] == tag, "Stale view")
        return raw
    check(not replay, "Missing view in replay")
    view = im.rotate(angle, expand=True) if angle else im
    buf = io.BytesIO()
    view.save(buf, format="PNG", compress_level=1)
    start = perf_counter()
    try:
        proc = subprocess.run([str(EXE), "stdin", "stdout", "--tessdata-dir", str(BIN/"tessdata"),
                               "-l", "eng+rus", "--psm", str(psm), "tsv"], input=buf.getvalue(),
                              capture_output=True, timeout=90, env={**os.environ, "OMP_THREAD_LIMIT":"1"})
        seconds = perf_counter()-start
        status = proc.returncode
        tokens = group(proc.stdout.decode()) if not status else group("")
    except subprocess.TimeoutExpired:
        seconds, status, tokens = perf_counter()-start, -1, group("")
    for stream in tokens.values():
        for t in stream:
            t["source_box"] = smoke.unrotate_box(t["box"], *im.size, angle)
    raw = dict(tag=tag, status=status, seconds=seconds, **tokens)
    save(file, raw)
    return raw


def load_image(r):
    with Image.open(r["path"]) as src:
        return ImageOps.exif_transpose(src).convert("RGB")


def capture(r, replay=False):
    im = load_image(r)
    views = {}
    for p in PSMS:
        for angle in ANGLES if r["trigger"] else (0,):
            name = f"{p}_{angle}"
            file = LOCAL / "views" / r["panel"] / f"{r['index']:03d}_{name}.json"
            views[name] = call(im, p, angle, file, r["fp"], replay)
    return views


def select(views):
    return max(views, key=lambda v: round(mean(t["confidence"] for t in v["lines"]), 8) if v["lines"] else 0)


def overlay(primary, candidate):
    return {k: candidate[k] if field["status"] in NONVALUE and candidate[k]["status"] == "value"
            else field for k, field in primary.items()}


def propose(r, views):
    systems = {"frozen":r["frozen"], "extrema":r["strong"]}
    chosen = {}
    for p in PSMS:
        upright = views[f"{p}_0"]
        best = select([v for v in views.values() if v["tag"]["psm"] == p])
        chosen[str(p)] = best["tag"]["angle"]
        for unit in ("words", "lines"):
            pred = cy.fields(upright[unit])
            systems[f"raw_{p}_{unit}"] = pred
            for mode, v in (("upright", upright), ("selected", best)):
                alt = cy.fields(v[unit]) if r["trigger"] else {}
                for base in ("frozen", "extrema"):
                    systems[f"{base}_{p}_{unit}_{mode}"] = overlay(systems[base], alt) if alt else systems[base]
    gates = {k: q.operational_gates(out, r["quality"])["combined"] and
             (r["kind"] not in FULL_TYPES or schema(out, REQ)) for k,out in systems.items()}
    return dict(fp=r["fp"], chosen=chosen, systems=systems, gates=gates)


def execute(replay=False):
    rows = inputs()
    print("Verified development inputs and triggers", len(rows), sum(r["trigger"] for r in rows), flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        views = list(pool.map(lambda r: capture(r, replay), rows))
    decisions = [propose(r,v) for r,v in zip(rows, views)]
    seal = LOCAL / "seal.json"
    check(not replay or seal.exists(), "Missing sealed predictions")
    save(seal, dict(runtime=q.digest(__file__), decisions=decisions,
                    views=sha256(json.dumps(views, sort_keys=True).encode()).hexdigest()))
    print("Sealed", sum(map(len, views)), "runtime calls", flush=True)
    return rows, views, decisions


if __name__ == "__main__":
    execute()
