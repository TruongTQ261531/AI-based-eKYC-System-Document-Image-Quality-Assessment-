"""Acquire only ranked MIDV members from checked author TAR offsets."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from ftplib import Error as FTPError
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import time

from research.external_midv2020 import header, padded
from research.fetch_annotations import read_range
from .acquire_dev_panel import DATA, DEV_ROOT, TAR_PATHS, annotations, scan_dir_offsets
from .confirmatory_acquire import (PRIVATE, PREFIXES, PER_TYPE, InvalidPair, archive_path, collect_pair,
                                   content_checks, encode, member_data, metadata, seal, seal_lineage)
from .run_modular import digest


def bounded(kind, offset, length):
    local = archive_path(kind)
    if local.is_file() and local.stat().st_size >= offset + length:
        with local.open("rb") as stream:
            stream.seek(offset)
            return stream.read(length)
    for attempt in range(3):
        try:
            return read_range(TAR_PATHS[kind], offset, length)
        except (OSError, FTPError, EOFError):
            if length > 1_048_576:
                first = min(1_048_576, length//2)
                return bounded(kind, offset, first) + bounded(kind, offset + first, length - first)
            if attempt == 2:
                raise
            time.sleep(attempt + 1)


def directories(meta):
    result = {k: json.loads((DATA / f"{k}_directory_offsets.json").read_bytes())
              for k in ("photo", "templates")}
    result["scan"] = scan_dir_offsets(meta["scan"], annotations(PREFIXES["scan"])[1])
    return result


def checked_index(kind, code, table, directory):
    local = PRIVATE / "indices" / f"{kind}_{code}.json"
    if local.exists():
        rows = json.loads(local.read_bytes())
    else:
        historic = DEV_ROOT / "indices" / f"{kind}_{code}_index.json"
        rows = json.loads(historic.read_bytes()) if historic.exists() else []
    offset = directory + 512
    result = {}
    for row in rows:
        name, size, data_offset, pin = (row[k] for k in ("filename", "bytes", "offset", "header_sha256"))
        if name in result or data_offset != offset + 512 or size != table[name]["size"]:
            raise ValueError("Indexed prefix disagrees with the author directory and annotations")
        result[name] = (data_offset, size, pin)
        offset = data_offset + padded(size)
    if not rows:
        name, size = header(bounded(kind, directory, 512))
        if name.rstrip("/") != f"images/{code}" or size:
            raise ValueError("Author TAR directory header mismatch")
    while len(result) < len(table):
        raw = bounded(kind, offset, 512)
        path, size = header(raw)
        name = PurePosixPath(path).name
        if path != f"images/{code}/{name}" or name in result or name not in table or size != table[name]["size"]:
            raise ValueError(f"Author {kind} TAR member does not reconcile for {code}")
        pin = hashlib.sha256(raw).hexdigest()
        result[name] = (offset + 512, size, pin)
        rows.append({"filename": name, "offset": offset + 512, "bytes": size, "header_sha256": pin})
        offset += 512 + padded(size)
        local.parent.mkdir(parents=True, exist_ok=True)
        temp = local.with_suffix(".writing")
        temp.write_bytes(encode(rows))
        temp.replace(local)
    return {(code, name): entry for name, entry in result.items()}


def fetch_member(kind, key, member):
    offset, size, pin = member
    raw = bounded(kind, offset - 512, size + 512)
    name = f"images/{key[0]}/{key[1]}"
    if header(raw[:512]) != (name, size) or hashlib.sha256(raw[:512]).hexdigest() != pin:
        raise ValueError(f"Read author {kind} payload does not match the verified member header")
    return member_data(io.BytesIO(raw), (512, size, pin))


def enroll_type(code, ranked, meta, starts):
    indices = {}
    for kind in TAR_PATHS:
        indices[kind] = checked_index(kind, code, meta[kind][code], starts[kind][code])
        print(f"Indexed {kind}/{code} from checked TAR headers", flush=True)
    rows, replacements, issues = [], [], Counter()
    for rank, name in enumerate(ranked):
        dest = PRIVATE / "verified_pairs" / code / f"{rank:03d}.json"
        if dest.exists():
            pair = json.loads(dest.read_bytes())
            if any(Path(r["image_path"]).name != name or digest(Path(r["image_path"])) != r["sha256"] for r in pair):
                raise ValueError("Reused capture bytes differ from the verified pair checkpoint")
        else:
            try:
                pair = collect_pair(code, name, meta, indices, fetch_member)
            except InvalidPair as exc:
                issues[str(exc)] += 1
                replacements.append({"type": code, "archive_name": name, "reason": str(exc)})
                continue
            seal(dest, encode(pair))
        rows.extend(pair)
        if len(rows) == 2 * PER_TYPE:
            break
        if len(rows) % 12 == 0:
            print(f"Verified {code}: {len(rows)//2}/{PER_TYPE} pairs", flush=True)
    if len(rows) != 2 * PER_TYPE:
        raise ValueError(f"Could not verify 36 pairs in {code}: {dict(issues)}")
    corroboration = content_checks(rows, meta["templates"][code])
    print(f"Verified {code}: {PER_TYPE}/{PER_TYPE} pairs", flush=True)
    return rows, dict(issues), corroboration, replacements


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    frozen = json.loads((PRIVATE / "plan.json").read_bytes())
    if any(digest(path) != frozen["archive_prefix_sha256"][k] for k, path in PREFIXES.items()):
        raise ValueError("Metadata prefixes changed since selection")
    meta = metadata()
    starts = directories(meta)
    all_rows, attrition, corroboration, replacements = [], {}, {}, []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {k: pool.submit(enroll_type, k, ranked, meta, starts) for k, ranked in frozen["ranked"].items()}
        for kind, result in futures.items():
            rows, attrition[kind], corroboration[kind], replaced = result.result()
            all_rows.extend(rows)
            replacements.extend(replaced)
    seal_lineage(frozen, all_rows, attrition, corroboration, replacements, {
        "method": "bounded author TAR reads checked against per-member header, size and metadata",
        "archive_payload_checks": {"scan": 360, "photo": 360, "templates": 360},
        "metadata_prefix_sha256": frozen["archive_prefix_sha256"],
    })


if __name__ == "__main__":
    main()
