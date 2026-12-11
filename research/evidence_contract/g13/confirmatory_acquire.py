"""Prepare and verify the private confirmatory inputs without model inference."""
import argparse
from collections import Counter
from contextlib import contextmanager
import hashlib
import io
import json
from pathlib import Path
import shutil
from statistics import mean
import subprocess
import tarfile
import time

import cv2
import numpy as np
from PIL import Image

from research.external_midv2020 import displayed_geometry, header
from research.recovery_acquire import read_retry
from research.v2_acquire import fields_for
from .acquire_dev_panel import ARCHIVE_SIZES, DATA, TAR_PATHS, annotations, camera_condition
from .exposure_audit import audit_exposure
from .gate_transfer import ARMS, select_threshold, stable_hash
from .gate_transfer_resources import ftp_metadata, inspect
from .qualification import HERE, PANELS, ROOT, records
from .qualification_lineage import field_match, field_patch
from .run_dev_pilot import dev_refs
from .run_modular import LOCAL, LOCK, READER, digest
from .verify_inputs import content_patch, correlation


PRIVATE = LOCAL / "confirmatory"
PROTOCOL = HERE / "EASE_GATE_CONFIRMATORY_PROTOCOL_20261211.md"
SOURCE = HERE / "confirmatory_source_receipt.json"
PREFLIGHT = HERE / "confirmatory_preflight.json"
SEED = "ease-gate-confirm-v1"
PER_TYPE = 36
PREFIXES = {"photo": DATA / "head.bin", "templates": DATA / "template_head.bin",
            "scan": LOCAL / "scan_head.bin"}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def seal(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Existing sealed artifact differs: {path.name}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".writing")
    temp.write_bytes(data)
    temp.replace(path)


def calibrate():
    evidence = json.loads((HERE / "eac_mt_method_aggregate.json").read_bytes())["evidence"]
    scores = {arm: [] for arm in ARMS}
    calibration = {}
    for panel, (_, old, count, manifest_hash) in PANELS.items():
        calibration[panel] = {"captures": count, "manifest_sha256": manifest_hash, "raw_chains": {}}
        for arm in ARMS:
            chain = hashlib.sha256()
            for i, record in enumerate(records(panel)):
                path = (old / f"{i:03d}_predicted.json" if arm == ARMS[0]
                        else ROOT / arm / panel / f"{i:03d}.json")
                raw = path.read_bytes()
                chain.update(hashlib.sha256(raw).digest())
                observation = json.loads(raw)
                if observation["image_sha256"] != record["sha256"]:
                    raise ValueError("Development checkpoint and image manifest differ")
                tokens = observation["tokens"]
                scores[arm].append(mean(t["confidence"] for t in tokens) if tokens else 0.0)
            pin = chain.hexdigest()
            if pin != evidence[panel][arm]["raw_checkpoint_chain_sha256"]:
                raise ValueError("Development checkpoint chain differs from reviewed evidence")
            calibration[panel]["raw_chains"][arm] = pin
    result = {arm: {**select_threshold(values), "available": len(values)} for arm, values in scores.items()}
    result["calibration"] = calibration
    result["archived_source_cutoff"] = json.loads(LOCK.read_bytes())["review_thresholds"][READER]["fixed_completion"]
    return result


def metadata():
    result = {name: annotations(path)[0] for name, path in PREFIXES.items()}
    universe = lambda table: {(kind, fn) for kind, rows in table.items() for fn in rows}
    keys = [universe(table) for table in result.values()]
    if len(keys[0]) != 1000 or any(k != keys[0] for k in keys[1:]):
        raise ValueError("The complete three-archive metadata frames do not agree")
    return result


def quad_for(annotation):
    shape, = [r["shape_attributes"] for r in annotation["regions"]
              if r["region_attributes"].get("field_name") == "doc_quad"]
    quad = [list(p) for p in zip(shape["all_points_x"], shape["all_points_y"], strict=True)]
    if np.shape(quad) != (4, 2) or not np.isfinite(quad).all() or not cv2.isContourConvex(np.float32(quad)):
        raise ValueError("Invalid author quadrilateral")
    return quad


def refs_for(kind, fields):
    refs, _ = dev_refs({"document_type": kind, "fields": fields})
    if not refs:
        raise ValueError("Template has no eligible critical field")
    return refs


def plan(meta):
    historical, candidates = audit_exposure()
    dev_ids = {r["physical_document_id"] for r in records("dev30")}
    pilot_ids = {r["physical_document_id"] for r in records("pilot20")}
    untouched = set(candidates) - dev_ids
    pinned = json.loads((HERE / "g13_11_lineage_aggregate.json").read_bytes())
    frame_sha = hashlib.sha256(json.dumps(sorted(untouched)).encode()).hexdigest()
    if (len(untouched), frame_sha, len(set(candidates) & dev_ids), len(set(candidates) & pilot_ids)) != (
            pinned["remaining_untouched_candidates"], pinned["remaining_untouched_sha256"], 30, 0):
        raise ValueError("Current exposure inventories do not reconcile with the archived eligible frame")
    ranked = {}
    excluded = Counter()
    for kind, templates in sorted(meta["templates"].items()):
        pool = []
        for fn, template in templates.items():
            pid = f"midv2020/{kind}/{Path(fn).stem}"
            if pid not in untouched:
                continue
            try:
                for medium in ("scan", "photo"):
                    quad_for(meta[medium][kind][fn])
                refs_for(kind, [{"author_key": r["region_attributes"]["field_name"],
                                 "value": r["region_attributes"]["value"]}
                                for r in template["regions"] if r["region_attributes"].get("value")])
            except (KeyError, ValueError):
                excluded[kind] += 1
                continue
            pool.append(fn)
        ranked[kind] = sorted(pool, key=lambda fn: stable_hash(f"{SEED}/midv2020/{kind}/{Path(fn).stem}"))
    if len(ranked) != 10 or min(map(len, ranked.values())) < PER_TYPE:
        raise ValueError("Cannot establish 36 eligible IDs in every type")
    return {"ranked": ranked, "frame_sha256": frame_sha, "historical": historical["known_exposed_or_cached_ids"],
            "dev30": len(dev_ids), "metadata_exclusions": dict(excluded),
            "archive_prefix_sha256": {key: digest(path) for key, path in PREFIXES.items()},
            "thresholds": calibrate()}


def archive_path(kind):
    return PRIVATE / "archives" / Path(TAR_PATHS[kind]).name


def source_probe():
    control = ftp_metadata()
    if control["status"] != "VERIFIED":
        raise ValueError(f"Author FTP control check failed: {control}")
    for kind, source in TAR_PATHS.items():
        raw = read_retry(source, 0, 512)
        if header(raw) != ("annotations/", 0) or raw != PREFIXES[kind].read_bytes()[:512]:
            raise ValueError(f"Author FTP header disagrees with local metadata prefix: {kind}")
    seal(SOURCE, encode({**control, "archive_payload_bytes": 1536, "tar_headers_read": 3}))


@contextmanager
def archive_transfer_lock(path):
    import msvcrt

    with path.with_suffix(".transfer-lock").open("a+b") as lock:
        while True:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                time.sleep(5)
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def download(kind):
    path = archive_path(kind)
    path.parent.mkdir(parents=True, exist_ok=True)
    with archive_transfer_lock(path):
        transfer(kind, path)


def transfer(kind, path):
    size = ARCHIVE_SIZES[kind]
    present = path.stat().st_size if path.exists() else 0
    if present > size:
        raise ValueError("Partial archive is larger than the pinned archive")
    if present < size:
        if shutil.disk_usage(path.parent).free < size - present + 4_000_000_000:
            raise ValueError("Insufficient storage for archive, selected pairs and reserve")
        subprocess.run(["curl.exe", "--fail", "--silent", "--show-error", "--retry", "4",
                        "--retry-delay", "3", "--connect-timeout", "20", "--speed-limit", "1024",
                        "--speed-time", "45", "--continue-at", "-", "--output", str(path),
                        "ftp://smartengines.com" + TAR_PATHS[kind]], check=True)
    with path.open("rb") as stream:
        prefix = PREFIXES[kind].read_bytes()
        if path.stat().st_size != size or stream.read(len(prefix)) != prefix:
            raise ValueError("Author archive differs from the pinned size or metadata prefix")
    print(f"Verified {kind} archive size and metadata prefix ({size} bytes)", flush=True)


def archive_index(kind, meta):
    path = archive_path(kind)
    if path.stat().st_size != ARCHIVE_SIZES[kind] or annotations(path)[0] != meta:
        raise ValueError(f"Archive/metadata mismatch for {kind}")
    members = {}
    with tarfile.open(path, "r:") as tar, path.open("rb") as raw:
        for entry in tar:
            parts = Path(entry.name).parts
            if len(parts) != 3 or parts[0] != "images":
                continue
            _, code, name = parts
            if not entry.isfile() or code not in meta or name not in meta[code]:
                raise ValueError(f"Unexpected member in {kind} archive")
            raw.seek(entry.offset)
            block = raw.read(512)
            key = (code, name)
            if key in members or header(block) != (entry.name, meta[code][name]["size"]):
                raise ValueError(f"Duplicate or mismatched TAR header in {kind} archive")
            members[key] = (entry.offset_data, entry.size, hashlib.sha256(block).hexdigest())
    return members


class InvalidPair(ValueError):
    """A reproducibly invalid capture pair, eligible for same-type replacement."""


def member_data(archive, member):
    offset, length, _ = member
    archive.seek(offset)
    raw = archive.read(length)
    if len(raw) != length:
        raise IOError("Short read in local author archive")
    try:
        with Image.open(io.BytesIO(raw)) as im:
            dims = im.size
            im.verify()
    except (ValueError, OSError):
        raise InvalidPair("invalid_jpeg") from None
    return raw, dims


def collect_pair(code, name, meta, indices, read_member):
    key = code, name
    if any(key not in idx for idx in indices.values()):
        raise InvalidPair("missing_archive_member")
    template, dims = read_member("templates", key, indices["templates"][key])
    template_sha = hashlib.sha256(template).hexdigest()
    rows = []
    for mode in ("scan", "photo"):
        raw, _ = read_member(mode, key, indices[mode][key])
        dest = PRIVATE / "captures" / mode / code / name
        seal(dest, raw)
        geometry = displayed_geometry(dest)
        quad = quad_for(meta[mode][code][name])
        width, height = geometry["width"], geometry["height"]
        points = np.float32(quad)
        if np.any(points < -1) or np.any(points > np.float32([width, height]) + 1):
            raise InvalidPair("quad_outside_exif_frame")
        img = cv2.imread(str(dest), cv2.IMREAD_COLOR)
        if img is None or (img.shape[1], img.shape[0]) != (width, height):
            raise InvalidPair("decoded_frame_mismatch")
        fields = fields_for(code, name, quad, dims, meta["templates"])
        offset, size, hdr = indices[mode][key]
        rows.append({"physical_document_id": f"midv2020/{code}/{Path(name).stem}",
                     "document_type": code, "capture_modality": mode, "image_path": dest.as_posix(),
                     "sha256": digest(dest), "quad": quad, "displayed_dimensions": [width, height],
                     "template_dimensions": dims, "fields": fields, "template_sha256": template_sha,
                     "archive_member_offset": offset, "archive_member_bytes": size, "header_sha256": hdr,
                     "capture_condition": camera_condition(Path(name).stem) if mode == "photo" else "upright_flatbed",
                     "MRZ_applicability": {"mrz_line0", "mrz_line1"} <= {f["author_key"] for f in fields}})
    if len({template_sha, *(r["sha256"] for r in rows)}) != 3:
        raise InvalidPair("duplicate_scan_photo_or_template")
    if refs_for(code, rows[0]["fields"]) != refs_for(code, rows[1]["fields"]):
        raise InvalidPair("unequal_capture_references")
    return rows


def content_checks(rows, templates):
    """Corroborate the archive pairing using the existing mock-document patch checks."""
    pairs = {}
    for row in rows:
        path = Path(row["image_path"])
        img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        patch = content_patch(row, templates[path.name], img)
        fields = {r["author_key"]: field_patch(r, img) for r in row["fields"]
                  if r["author_key"] in ("number", "birth_date", "expiry_date", "name", "surname")}
        pairs.setdefault(row["physical_document_id"], {})[row["capture_modality"]] = (patch, fields)
    counts = Counter()
    for pid, pair in pairs.items():
        scan_p, scan_f = pair["scan"]
        photo_p, photo_f = pair["photo"]
        others = [p["photo"] for other, p in pairs.items() if other != pid]
        portrait = all(correlation(scan_p, photo_p) > correlation(scan_p, p) for p, _ in others)
        true_field_match = field_match(scan_f, photo_f)
        text = all(true_field_match > field_match(scan_f, f)
                   for _, f in others if scan_f.keys() & f.keys())
        counts.update({"portrait_unique_top_match": int(portrait), "field_patch_unique_top_match": int(text),
                       "at_least_one_unique_top_match": int(portrait or text), "neither_unique_top_match": int(not (portrait or text))})
    return dict(counts)


def collect():
    from contextlib import ExitStack

    frozen = json.loads((PRIVATE / "plan.json").read_bytes())
    meta = metadata()
    if any(digest(path) != frozen["archive_prefix_sha256"][k] for k, path in PREFIXES.items()):
        raise ValueError("Metadata prefixes changed since selection")
    indices = {kind: archive_index(kind, meta[kind]) for kind in TAR_PATHS}
    all_rows, attrition, corroboration = [], {}, {}
    replacements = []
    with ExitStack() as stack:
        streams = {kind: stack.enter_context(archive_path(kind).open("rb")) for kind in TAR_PATHS}
        for kind, ranked in frozen["ranked"].items():
            rows, issues = [], Counter()
            for fn in ranked:
                try:
                    rows.extend(collect_pair(kind, fn, meta, indices,
                                             lambda md, _, entry: member_data(streams[md], entry)))
                except InvalidPair as exc:
                    issues[str(exc)] += 1
                    replacements.append({"type": kind, "archive_name": fn, "reason": str(exc)})
                if len(rows) == 2 * PER_TYPE:
                    break
            if len(rows) != 2 * PER_TYPE:
                raise ValueError(f"Could not verify 36 pairs in {kind}: {dict(issues)}")
            all_rows.extend(rows)
            attrition[kind] = dict(issues)
            corroboration[kind] = content_checks(rows, meta["templates"][kind])
            print(f"Verified {kind}: {PER_TYPE} pairs", flush=True)
    seal_lineage(frozen, all_rows, attrition, corroboration, replacements, {
        "method": "complete author TARs",
        "archive_sha256": {k: digest(archive_path(k)) for k in TAR_PATHS},
    })


def seal_lineage(frozen, all_rows, attrition, corroboration, replacements, archive_verification):
    if len({r["sha256"] for r in all_rows}) != len(all_rows):
        raise ValueError("Duplicate image content across selected captures")
    seal(PRIVATE / "roster.json", encode(all_rows))
    seal(PRIVATE / "replacements.json", encode(replacements))
    seal(PRIVATE / "lineage.json", encode({
        "ids_by_type": {k: PER_TYPE for k in frozen["ranked"]}, "captures": len(all_rows),
        "physical_ids": len(all_rows)//2, "preinference_pair_replacements": attrition,
        "roster_sha256": digest(PRIVATE / "roster.json"),
        "selected_ids_sha256": hashlib.sha256(encode(sorted({r["physical_document_id"] for r in all_rows}))).hexdigest(),
        "capture_hash_chain_sha256": hashlib.sha256(b"".join(bytes.fromhex(r["sha256"]) for r in all_rows)).hexdigest(),
        "replacement_log_sha256": digest(PRIVATE / "replacements.json"),
        "eligible_fields": sum(len(refs_for(r["document_type"], r["fields"])) for r in all_rows),
        "archive_verification": archive_verification,
        "scan_photo_content_corroboration": corroboration,
        "selected_image_bytes": sum(r["archive_member_bytes"] for r in all_rows),
        "retrospective_td3_captures": sum(r["MRZ_applicability"] for r in all_rows),
    }))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "probe", "receipt", "download", "collect"))
    parser.add_argument("--archive", choices=TAR_PATHS)
    args = parser.parse_args()
    if args.step == "prepare":
        resources = inspect()
        if not all(resources["source_entitlement_receipts_match_pins"].values()) or not all(
                a["verified"] for a in resources["assets"].values()):
            raise ValueError("Installed weight or entitlement receipt verification failed")
        prospective = plan(metadata())
        seal(PRIVATE / "plan.json", encode(prospective))
        print(json.dumps({"frame_sha256": prospective["frame_sha256"],
                          "eligible_by_type": {k: len(v) for k, v in prospective["ranked"].items()},
                          "thresholds": {a: prospective["thresholds"][a] for a in ARMS},
                          "free_bytes": resources["free_disk_bytes_at_check"]}, indent=2))
    elif args.step == "probe":
        source_probe()
    elif args.step == "receipt":
        frozen = json.loads((PRIVATE / "plan.json").read_bytes())
        if PREFLIGHT.exists():
            if json.loads(PREFLIGHT.read_bytes())["private_plan_sha256"] != digest(PRIVATE / "plan.json"):
                raise ValueError("Existing preflight receipt pins a different private plan")
            return
        resources = inspect()
        receipt = {
            "status": "THRESHOLDS_AND_ELIGIBLE_FRAME_FROZEN",
            "roster_rank_seed": SEED,
            "planned_ids_by_type": {k: PER_TYPE for k in frozen["ranked"]},
            "eligible_before_pair_verification_by_type": {k: len(v) for k, v in frozen["ranked"].items()},
            "metadata_exclusions": frozen["metadata_exclusions"],
            "history": {"initial_exposures": frozen["historical"], "additional_development": frozen["dev30"]},
            "frame_sha256": frozen["frame_sha256"],
            "ranked_candidate_and_reserve_sha256": hashlib.sha256(encode(frozen["ranked"])).hexdigest(),
            "private_plan_sha256": digest(PRIVATE / "plan.json"),
            "protocol_lf_sha256": hashlib.sha256(PROTOCOL.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "thresholds": frozen["thresholds"],
            "author_source_receipt_sha256": hashlib.sha256(encode(json.loads(SOURCE.read_bytes()))).hexdigest(),
            "resources": {k: resources[k] for k in ("assets", "free_disk_bytes_at_check", "installed_versions",
                                                   "source_entitlement_receipts_match_pins")},
        }
        seal(PREFLIGHT, encode(receipt))
    elif args.step == "download":
        if not args.archive or not (PRIVATE / "plan.json").is_file():
            parser.error("download requires --archive and a sealed plan from prepare")
        download(args.archive)
    else:
        collect()


if __name__ == "__main__":
    main()
