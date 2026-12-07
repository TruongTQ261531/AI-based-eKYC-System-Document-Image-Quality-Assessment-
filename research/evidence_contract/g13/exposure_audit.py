"""Deterministic exposure and lineage audit across local MIDV-2020 inventories.

Outputs aggregate counts and deterministic unexposed candidate ordering only;
never reads or emits raw document field values.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

from research.g13_acquire import DATA, annotations


def extract_midv_ids(obj, found=None):
    if found is None:
        found = set()
    if isinstance(obj, dict):
        for key in ("physical_id", "uid", "physical_document_id"):
            val = obj.get(key)
            if isinstance(val, str) and val.startswith("midv2020/"):
                found.add(val)
        if isinstance(obj.get("code"), str) and isinstance(obj.get("filename"), str):
            found.add(f"midv2020/{obj['code']}/{Path(obj['filename']).stem}")
        for v in obj.values():
            extract_midv_ids(v, found)
    elif isinstance(obj, list):
        for v in obj:
            extract_midv_ids(v, found)
    elif isinstance(obj, str):
        for m in re.findall(r"midv2020/[a-z_]+/\d+", obj):
            found.add(m)
    return found


def audit_exposure():
    photos, _ = annotations(DATA / "head.bin")
    templates, _ = annotations(DATA / "template_head.bin")
    candidates = {
        f"midv2020/{k}/{Path(fn).stem}"
        for k in set(photos) & set(templates)
        for fn in set(photos[k]) & set(templates[k])
    }

    exposed_by_file = {}
    all_exposed = set()
    for base in (Path("research/data"), Path("research/results")):
        if not base.exists():
            continue
        for p in sorted(base.rglob("*.json")):
            name = p.name.lower()
            if not any(tok in name for tok in ("source", "sample", "selection", "run", "manifest", "split", "audit")):
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            ids = extract_midv_ids(data) & candidates
            if ids:
                exposed_by_file[p.as_posix()] = len(ids)
                all_exposed.update(ids)

    local_jpgs = defaultdict(set)
    for p in Path("research/data").rglob("*.jpg"):
        m = re.search(r"([a-z_]+)[/\\](\d+)\.jpg$", p.as_posix())
        if m:
            pid = f"midv2020/{m.group(1)}/{m.group(2)}"
            if pid in candidates:
                local_jpgs[p.parts[2]].add(pid)
                all_exposed.add(pid)

    unexposed = candidates - all_exposed
    return {
        "total_candidates": len(candidates),
        "known_exposed_or_cached_ids": len(all_exposed),
        "remaining_unexposed_candidates": len(unexposed),
        "remaining_unexposed_by_type": dict(sorted(Counter(pid.split("/")[1] for pid in unexposed).items())),
        "exposed_by_inventory_file": exposed_by_file,
        "local_jpgs_by_subdir": {k: len(v) for k, v in sorted(local_jpgs.items())},
        "caveat": "Vendor/pretraining exposure of MIDV-2020 outside checked local manifests remains UNKNOWN.",
    }, sorted(unexposed)


def select_unexposed(per_type=3, seed="g13.10-d/20261207"):
    _, unexposed = audit_exposure()
    by_type = defaultdict(list)
    for pid in unexposed:
        by_type[pid.split("/")[1]].append(pid)
    selected = []
    for kind in sorted(by_type):
        pool = sorted(
            by_type[kind],
            key=lambda pid: hashlib.sha256(f"{seed}/{pid}".encode()).hexdigest(),
        )
        if len(pool) < per_type:
            raise ValueError(f"Insufficient unexposed candidates for {kind}")
        selected.extend(pool[:per_type])
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select-per-type", type=int, default=0)
    args = parser.parse_args()
    report, _ = audit_exposure()
    if args.select_per_type > 0:
        chosen = select_unexposed(per_type=args.select_per_type)
        report["selected_development_ids_count"] = len(chosen)
        report["selected_development_ids_sha256"] = hashlib.sha256(
            json.dumps(chosen).encode()
        ).hexdigest()
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
