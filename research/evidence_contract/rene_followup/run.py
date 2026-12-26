"""CLI for the local phase. Run as a module from the Git checkout root."""
import argparse
import json
import tempfile
from pathlib import Path

import cv2
import numpy as np

from .analysis import ROOT, digest, dumps, export, require
from .cohort import PROTOCOL as P, audit, fingerprint, pixel_hash, read_image, seal, sha, verify
from .runtime import benchmark, engines, evaluate, reference_crops
from .verify import verify_plan


def prepare(root, name):
    """Attach byte and decoded pixel hashes to local roster or prior exposure index."""
    records = []
    for line in (root/(name+".source.jsonl")).read_bytes().splitlines():
        record = json.loads(line)
        path = (root/record["image"]).resolve()
        require(path.is_relative_to(root), "image outside private input")
        data = path.read_bytes()
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
        require(img is not None, "unreadable input")
        record.update(sha256=sha(data), pixels=pixel_hash(img))
        if name == "history":
            record = {k: record[k] for k in ("document", "clip", "frame", "template", "sha256", "pixels")}
        else:
            record["fields"].sort(key=lambda x: x["key"])
        records.append(record)
    require(records, "empty input")
    records.sort(key=lambda x: x["sha256"])
    with (root/(name+".jsonl")).open("x", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(json.dumps(r, allow_nan=False) for r in records)+"\n")


def save_results(out, info, receipt, timing, results):
    report = dict(scope=info["scope"], lock_sha256=receipt, versions=info["versions"],
                  opencv=info["opencv"], python=info["python"], timing=timing)
    export(out, "timing", timing["samples"], report)
    if results is None:
        return
    primary = results["reference"]["triage"]
    status = "exploratory"
    if (info["scope"] == "new_templates" and info["templates"] >= P["planning_templates"]
            and info["fields"] >= P["planning_fields"] and primary["inference"] == "paired_percentile"):
        status = "met_planning_counts"
    report = dict(scope=info["scope"], lock_sha256=receipt, planning_status=status,
                  primary=P["primary"], **results)
    export(out, "guard", results["guard"],
           {k: report[k] for k in ("scope", "lock_sha256", "guard", "near_status", "near_decisions")})
    rows = []
    for key in ("reference", "runtime", "reference_on_matched"):
        panel = report[key]
        q = panel["triage"]
        low, high = q.get("ci95_pp", [None, None])
        rows.append(dict(panel=key, scope=info["scope"], plan=status, fields=panel["n"],
                         correct_v5=panel["old_correct"], correct_v6=panel["new_correct"],
                         regressions=panel["regressions"], stable=panel["stable_or_increased"],
                         delta_pp=q.get("delta_pp"), lo_pp=low, hi_pp=high))
    export(out, "results", rows, report)


def private(path):
    path = Path(path).resolve()
    require(not path.is_relative_to(ROOT) or path.is_relative_to(ROOT/"research/private_outputs"),
            "use a private directory outside Git or research/private_outputs")
    return path


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["prepare", "audit", "lock", "run"])
    cli.add_argument("--input", required=True, type=private)
    cli.add_argument("--which", choices=["frames", "history"])
    cli.add_argument("--assets", type=Path)
    cli.add_argument("--work", type=private)
    cli.add_argument("--receipt")
    args = cli.parse_args()
    verify_plan()
    root = args.input
    cv2.setNumThreads(1)
    if args.action == "prepare":
        require(args.which, "specify --which")
        prepare(root, args.which)
        return
    if args.action == "audit":
        frames, info = audit(root)
        for frame in frames:
            reference_crops(read_image(root, frame), frame)
        print(dumps(info))
        return
    require(args.assets and args.work, "--assets and --work required")
    work, assets = args.work, args.assets.resolve()
    frames, info = fingerprint(root, assets)
    lock = work/"lock.json"
    if args.action == "lock":
        for frame in frames:
            reference_crops(read_image(root, frame), frame)
        work.mkdir(parents=True, exist_ok=False)
        print(seal(lock, info))
        return
    verify(lock, args.receipt, info)
    out = work/"aggregates"
    with (work/"STARTED").open("x", encoding="utf-8") as f:
        f.write(args.receipt+"\n")
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        readers = engines(assets, Path(tmp))
        timing = benchmark(root, frames, readers)
        results = None if info["scope"] == "timing_only" else evaluate(root, frames, readers)
    verify(lock, args.receipt, fingerprint(root, assets)[1])
    save_results(out, info, args.receipt, timing, results)
    seal(work/"COMPLETE.json", {f.name: digest(f) for f in sorted(out.iterdir())})
    print("Complete. Review aggregate outputs and the run receipt locally.")


if __name__ == "__main__":
    main()
