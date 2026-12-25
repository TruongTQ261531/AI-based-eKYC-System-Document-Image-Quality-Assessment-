"""SE.09.1 read-only inventory. No Reader construction or archive transfer."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
from concurrent.futures import ThreadPoolExecutor

import easyocr
import torch
import torchvision

from research.external_midv2020 import padded
from research.g13_acquire import LICENSE_SHA, README_SHA
from ... import confirmatory_acquire as source, confirmatory_run as locked
from ...acquire_dev_panel import ARCHIVE_SIZES, annotations, scan_dir_offsets
from ...exposure_audit import audit_exposure
from ...gate_transfer_resources import ftp_metadata
from ...qualification import records
from .se08r_cached_replay import ROLES

HERE = Path(__file__).parent
G13 = source.HERE
LOCAL = source.PRIVATE.parent
PRIVATE = source.PRIVATE
PLAN = json.loads((HERE / "se09_feasibility.json").read_bytes())
TYPES = {r["type"] for r in PLAN["planning"]["types"] if r["included"]}
LANG = "en sq az es et fi lv rs_latin sk".split()
KEY = rb"(?<![a-z])(" + b"|".join(k.encode() for k in ROLES) + rb")[\\/]+([0-9]{2})(?![0-9])"
PATH = re.compile(KEY, re.I)
NETWORK = re.compile(rb"\blatin_g[12]\b|\blatin\.pth\b", re.I)


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(path):
    return json.loads(path.read_bytes())


def blob(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def runtime(extra):
    config = easyocr.config
    upstream = PLAN["upstream"]
    root = Path(config.__file__).parent
    for key, name in (("reader_blob", "easyocr.py"), ("config_blob", "config.py")):
        check(blob(root / name) == upstream[key], key)
    check(easyocr.__version__ == "1.7.2", "Unexpected EasyOCR version")
    from types import SimpleNamespace
    unsupported = sorted(set(LANG) - set(config.all_lang_list))
    language_checks = {}
    for gen, key in (("gen1", "latin_g1"), ("gen2", "latin_g2")):
        try:
            easyocr.Reader.setLanguageList(SimpleNamespace(), LANG, config.recognition_models[gen][key])
            language_checks[key] = "OK"
        except FileNotFoundError as exc:
            language_checks[key] = "MISSING " + Path(exc.filename).name
    check(torch.tensor([1., 2.], device="cpu").sum().item() == 3., "CPU tensor")
    dirs = {Path(config.MODULE_PATH) / "model", Path.home() / ".EasyOCR/model",
            Path("models/easyocr"), *extra}
    old = {Path(m["file"]).name: m for m in read(Path("research/results/recovery_v4/legacy_panel.json"))["models"]}
    assets = {}
    configs = [config.recognition_models["gen1"]["latin_g1"],
               config.recognition_models["gen2"]["latin_g2"], config.detection_models["craft"]]
    for pin, model in zip(upstream["assets"], configs, strict=True):
        name = pin["name"]
        url = f"https://github.com/JaidedAI/EasyOCR/releases/download/{pin['tag']}/{pin['zip']}"
        check((model["filename"], model["url"], model["md5sum"]) ==
              (name, url, pin["upstream_model_md5"]), "Registry mismatch")
        files = {(d / name).resolve() for d in dirs if (d / name).is_file()}
        entry = {"registry_md5": model["md5sum"], "url": url, "local_sha256": None,
                 "local_md5": None, "status": "MISSING"}
        for p in files:
            with p.open("rb") as f:
                md5 = hashlib.file_digest(f, "md5").hexdigest()
            sha = source.digest(p)
            check(md5 == model["md5sum"] and entry["local_sha256"] in (None, sha), "Cache mismatch")
            if name == "craft_mlt_25k.pth":
                check((old[name]["sha256"], old[name]["source"]) == (sha, url), "Legacy detector")
            entry.update(local_sha256=sha, local_md5=md5, bytes=p.stat().st_size, status="HASH_MATCH")
        assets[name] = entry
    return dict(python=platform.python_version(), easyocr=easyocr.__version__, torch=torch.__version__,
                torchvision=torchvision.__version__, cpu_tensor=True, reader_and_config_blobs_verified=True,
                languages=LANG, unsupported=unsupported, language_checks=language_checks,
                assets=assets, separate_weight_terms_verified=False,
                free_bytes=shutil.disk_usage(".").free)


def pid(k, name):
    return f"midv2020/{k}/{Path(name).stem}"


def paired(rows, expected):
    counts = Counter((r["physical_document_id"], r["capture_modality"]) for r in rows)
    ids = {key[0] for key in counts}
    check(len(ids) == expected and counts == Counter((i, m) for i in ids for m in ("photo", "scan")),
          "Incomplete pair inventory")
    return ids


def exposures(spec, plan, universe):
    summary, old_free = audit_exposure()
    prior = universe - set(old_free)
    pilot, dev = paired(records("pilot20"), 20), paired(records("dev30"), 30)
    check(len(prior) == summary["known_exposed_or_cached_ids"] == 192 and pilot <= prior and
          dev <= set(old_free) and not prior & dev, "Historical inventory")
    ranked = {pid(k, name) for k, names in plan["ranked"].items() for name in names}
    frame = hashlib.sha256(json.dumps(sorted(ranked)).encode()).hexdigest()
    check(ranked == universe - prior - dev and len(ranked) == 778 and
          frame == spec["eligible_frame_sha256"] == read(G13 / "g13_11_lineage_aggregate.json")[
              "remaining_untouched_sha256"], "Frame mismatch")
    roster = paired(locked.validate_roster(spec), 360)
    log = PRIVATE / "replacements.json"
    check(source.digest(log) == spec["enrollment"]["replacement_log_sha256"], "Replacements")
    replaced = {pid(r["type"], r["archive_name"]) for r in read(log)}
    inspected = set()
    for k, names in plan["ranked"].items():
        for name in names[:36 + sum(i.split("/")[1] == k for i in replaced)]:
            inspected.add(pid(k, name))
    check(inspected == roster | replaced and inspected <= ranked and not roster & replaced, "Reserve order")
    for mode in ("photo", "scan"):
        files = (PRIVATE / "captures" / mode).glob("*/*.jpg")
        check({pid(p.parent.name, p.name) for p in files} == inspected, "Candidate cache mismatch")
    return prior, dev, pilot, roster, replaced


def keys(raw):
    return {f"midv2020/{k.decode().lower()}/{n.decode()}" for k, n in PATH.findall(raw)}


def structured(obj):
    if isinstance(obj, list):
        for row in obj:
            yield from structured(row)
    elif isinstance(obj, dict):
        name = obj.get("filename")
        kind = obj.get("code") or obj.get("document_type")
        if isinstance(kind, str) and kind in ROLES and isinstance(name, str):
            yield pid(kind, name)
        for row in obj.values():
            if isinstance(row, (list, dict)):
                yield from structured(row)


def files_in(roots):
    seen = set()
    for root in roots:
        check(root.is_dir(), "Inventory root unavailable")
        for folder, dirs, files in os.walk(root, onerror=raise_io):
            dirs[:] = [d for d in dirs if d not in
                       {".git", ".venv", "__pycache__", "node_modules", "site-packages"}]
            for name in files:
                p = Path(folder) / name
                if p not in seen:
                    seen.add(p)
                    yield p


def inventory(roots, universe):
    # Search for identity references only. No scoring, decoding or prediction joins.
    found = defaultdict(set)
    counts = Counter()

    def inspect_file(p):
        counts = Counter()
        name = p.name
        ext = p.suffix.lower()
        if ext not in {".json", ".jsonl", ".csv", ".tsv", ".txt", ".log", ".ndjson",
                       ".jpg", ".jpeg", ".png", ".tiff", ".tif", ".bmp", ".webp", ".py"}:
            return set(), Counter(), None
        if name in {"se09_feasibility.json", "se091_preflight.py", "se091_receipt.json"}:
            return set(), Counter(), None
        if ext in {".jpg", ".jpeg", ".png", ".tiff", ".tif", ".bmp", ".webp"}:
            return keys(p.as_posix().encode()), Counter(image_paths=1), ("image_paths", False)
        raw = p.read_bytes()
        lower = raw.lower()
        counts["text_files"] += 1
        if b"latin" in lower and NETWORK.search(lower):
            counts["latin_network_mentions"] += 1
        if ext == ".py":
            return set(), counts, None
        ids = keys(p.as_posix().encode())
        if b"passport" in lower or b"_id" in lower:
            ids.update(keys(lower))
        if name in {"lineage.json", "c2_candidates.json"} and b"physical_instance" in raw:
            # These historic tables include the entire metadata frame.
            rows = read(p)
            check(isinstance(rows, list), "Unexpected lineage format")
            ids = {r["physical_instance"] for r in rows if "EXPOSED_CONFIRMED" in
                   (r.get("historical_exposure"), r.get("exposure_state"))}
            counts["exposure_tables"] += 1
        elif b'"filename"' in raw and (b'"code"' in raw or b'"document_type"' in raw):
            if ext == ".json":
                ids.update(structured(json.loads(raw)))
            elif ext == ".jsonl":
                for line in raw.splitlines():
                    if line.strip():
                        ids.update(structured(json.loads(line)))
        ids &= universe
        if ids:
            counts["identity_bearing_files"] += 1
            category = "private" if "local" in p.parts else "cache" if "cache" in p.parts else "other"
            return ids, counts, (category, b"easyocr_en" in lower)
        return set(), counts, None

    with ThreadPoolExecutor(max_workers=8) as pool:
        for ids, tally, group in pool.map(inspect_file, files_in(roots)):
            counts.update(tally)
            if group:
                found[group[0]].update(ids)
                if group[1]:
                    found["easyocr_en_inventory"].update(ids)
    union = set().union(*found.values()) & universe
    return union, dict(counts=counts, distinct_by_group={k: len(v & universe) for k, v in found.items()},
                       distinct_union=len(union))


def raise_io(exc):
    raise exc


def overlaps(offset, size, lo, hi):
    # Only payload bytes. Indexing a TAR header is not inspection of an image.
    return max(0, min(offset + size, hi) - max(offset, lo))


def archive_inventory(meta, plan):
    check({k: source.digest(v) for k, v in source.PREFIXES.items()} == plan["archive_prefix_sha256"],
          "Author annotation pins")
    partial, full, totals = defaultdict(set), defaultdict(set), {}
    for medium, table in meta.items():
        path = source.archive_path(medium)
        size = path.stat().st_size
        check(0 < size <= ARCHIVE_SIZES[medium], "Archive prefix size")
        with path.open("rb") as f:
            check(f.read(source.PREFIXES[medium].stat().st_size) == source.PREFIXES[medium].read_bytes(),
                  "Local archive head")
        tail = (source.DATA / "tail.bin").read_bytes() if medium == "photo" else b""
        end = ARCHIVE_SIZES[medium]
        lo = end - len(tail)
        check(size <= lo, "Overlapping prefix and tail")
        starts = (scan_dir_offsets(table, annotations(source.PREFIXES["scan"])[1]) if medium == "scan"
                  else read(source.DATA / f"{medium}_directory_offsets.json"))
        checks = Counter()
        with path.open("rb") as stream:
            for k, start in sorted(starts.items(), key=lambda x: x[1]):
                rows = read(PRIVATE / "indices" / f"{medium}_{k}.json")
                check(len(rows) == 100 and {r["filename"] for r in rows} == set(table[k]), "Index join")
                offset = start + 1024
                for row in rows:
                    name, length = row["filename"], row["bytes"]
                    check(row["offset"] == offset and length == table[k][name]["size"] and
                          re.fullmatch("[0-9a-f]{64}", row["header_sha256"]), "Index integrity")
                    if offset <= size or offset - 512 >= lo:
                        if offset <= size:
                            stream.seek(offset - 512)
                            raw = stream.read(512)
                        else:
                            raw = tail[offset - 512 - lo:offset - lo or None]
                            checks["tail_headers"] += 1
                        check(hashlib.sha256(raw).hexdigest() == row["header_sha256"], "Header hash")
                        checks["verified_local_headers"] += 1
                    cached = overlaps(offset, length, 0, size) + overlaps(offset, length, lo, end)
                    key = pid(k, name)
                    if cached:
                        partial[medium].add(key)
                    if cached == length:
                        full[medium].add(key)
                    checks["index_members"] += 1
                    offset += padded(length) + 512
                following = min((x for x in starts.values() if x > start), default=end)
                check(0 <= following - (offset - 512) <= (10240 if following == end else 0), "Index end")
        check(checks["index_members"] == 1000 and (not tail or checks["tail_headers"]), "Incomplete index")
        totals[medium] = dict(checks, prefix_bytes=size, tail_bytes=len(tail),
                              cached_any=len(partial[medium]), cached_full=len(full[medium]))
    return partial, full, totals


def eligible(meta, ident):
    _, kind, number = ident.split("/")
    name = number + ".jpg"
    try:
        for mode in ("scan", "photo"):
            source.quad_for(meta[mode][kind][name])
        fields = [r["region_attributes"] for r in meta["templates"][kind][name]["regions"]]
        roles = source.refs_for(kind, [{"author_key": f["field_name"], "value": f["value"]}
                                      for f in fields if f.get("value")])
        return set(roles) == ROLES[kind]
    except (ValueError, KeyError):
        return False


def capacity(meta, sets, logged, partial, full):
    prior, dev, pilot, roster, replaced = sets
    known = set.union(*sets)
    payload = set.union(*partial.values())
    complete = set.union(*full.values())
    rows = {}
    for kind in sorted(TYPES):
        group = {pid(kind, name) for name in meta["scan"][kind]}
        ceiling = group - prior - dev - roster
        remaining = ceiling - replaced - logged
        ok = {key for key in remaining if eligible(meta, key)}
        clean = ok - payload
        rows[kind] = dict(old_ceiling=len(ceiling), replacements=len(group & replaced),
                          additional_logged=len(group & (logged - known)), role_or_quad_excluded=len(remaining - ok),
                          metadata_candidates=len(ok), cached_complete_member=len(ok & complete),
                          cached_any_bytes=len(ok & payload), no_cached_bytes=len(clean),
                          local_complete_pairs=len(ok & full["photo"] & full["scan"]),
                          development=len(group & (pilot | dev)))
    check(len(rows) == 9 and all(r["development"] == 5 for r in rows.values()), "Study types")
    check(sum(r["old_ceiling"] for r in rows.values()) == 377, "Historical ceiling")
    totals = {k: sum(r[k] for r in rows.values()) for k in next(iter(rows.values()))}
    return dict(by_type=rows, totals=totals, required_per_type=36,
                stratified_max_excluding_any_cache=sum(min(r["no_cached_bytes"], 36) for r in rows.values()),
                stratified_max_excluding_complete_cache=sum(min(36, r["metadata_candidates"] -
                                                              r["cached_complete_member"]) for r in rows.values()),
                minimum_metadata_candidates=min(r["metadata_candidates"] for r in rows.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", type=Path, default=[])
    parser.add_argument("--inventory", nargs="+", type=Path, default=[])
    parser.add_argument("--ftp-control", action="store_true")
    args = parser.parse_args()
    env = runtime(args.models)
    spec, lock_sha = locked.committed_lock()
    check(blob(locked.LOCK_PATH) == PLAN["source_blobs"]["lock"], "Original lock")
    check(source.digest(PRIVATE / "plan.json") == spec["private_plan_sha256"], "Plan hash")
    plan = read(PRIVATE / "plan.json")
    for key, pin in (("license", LICENSE_SHA), ("readme", README_SHA)):
        check(source.digest(LOCAL.parent / "d10_20261123" / f"ftp-midv2020-{key}.txt") == pin,
              "MIDV source receipt")
    control = ftp_metadata() if args.ftp_control else {"status": "SKIPPED"}
    control.pop("error", None)
    meta = source.metadata()
    universe = {pid(k, n) for k, table in meta["scan"].items() for n in table}
    sets = exposures(spec, plan, universe)
    partial, full, totals = archive_inventory(meta, plan)
    logged, report = inventory([Path("research"), *args.inventory], universe)
    check(set.union(*sets) <= logged, "Missing known exposure inventory")
    cohort = capacity(meta, sets, logged, partial, full)
    report["groups"] = dict(zip(("historical", "dev30", "pilot20_within_historical",
                                 "confirmation", "replaced"), map(len, sets), strict=True))
    blockers = [name for name, asset in env["assets"].items() if asset["status"] == "MISSING"]
    if env["unsupported"] or any(v != "OK" for v in env["language_checks"].values()):
        blockers.append("FIXED_LANGUAGE_LIST")
    if cohort["stratified_max_excluding_any_cache"] < 324:
        blockers.append("CACHE_FREE_QUOTA")
    if cohort["minimum_metadata_candidates"] < 36:
        blockers.append("INSUFFICIENT_METADATA")
    if any(r["local_complete_pairs"] < 36 for r in cohort["by_type"].values()):
        blockers.append("PAIRED_PAYLOADS_UNVERIFIED")
    result = dict(status="HOLD_PREFLIGHT_ONLY", blockers=blockers, runtime=env, original_lock_sha256=lock_sha,
                  midv_receipts_verified=True, author_control=control, local_archives=totals,
                  exposure=report, capacity=cohort, downloads=0, inference_calls=0,
                  smoke="NOT_RUN", cpu_inference_seconds=None, peak_inference_memory=None,
                  estimated_inference_cost=None, protocol_locked=False)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
