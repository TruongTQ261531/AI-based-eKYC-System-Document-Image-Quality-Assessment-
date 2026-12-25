"""Acquire the bounded 30-ID independent G13.10-D development panel from MIDV-2020 FTP.

Selects 3 deterministic unexposed IDs per type (30 physical IDs, 60 paired
scan/photo captures) strictly disjoint from the 192 exposed IDs in
exposure_audit.py. Verifies every TAR header checksum, filename, member size,
JPEG integrity, EXIF display dimensions, and author doc_quad/template join.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile

from PIL import Image

from research.external_midv2020 import displayed_geometry, header, padded
from research.recovery_acquire import read_retry
from research.v2_acquire import fields_for
from .exposure_audit import audit_exposure

DATA = Path("research/data/midv2020")
V4_DIR = Path("research/data/recovery_v4/midv")
DEV_ROOT = Path("research/evidence_contract/local/g13/dev_panel")
SEED = "g13.10-d/20261207"
ARCHIVE_SIZES = {"photo": 4002467840, "templates": 863293440, "scan": 1149143040}
TAR_PATHS = {
    "photo": "/midv-2020/dataset/photo.tar",
    "templates": "/midv-2020/dataset/templates.tar",
    "scan": "/midv-2020/dataset/scan_upright.tar",
}


def annotations(path):
    by_code = {}
    with tarfile.open(path, "r:") as archive:
        for entry in archive:
            if entry.name == "images":
                if len(by_code) != 10:
                    raise ValueError("Incomplete annotation block")
                return by_code, entry.offset_data
            if entry.name.endswith(".json"):
                data = json.load(archive.extractfile(entry))
                rows = {r["filename"]: r for r in data["_via_img_metadata"].values()}
                if len(rows) != 100:
                    raise ValueError("Incomplete type inventory")
                by_code[Path(entry.name).stem] = rows
    raise ValueError("No images directory")


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def scan_dir_offsets(scan_meta, scan_start):
    offsets = {}
    offset = scan_start
    photo_order = json.loads((DATA / "photo_directory_offsets.json").read_text())
    for code in sorted(scan_meta, key=photo_order.get):
        offsets[code] = offset
        offset += 512 + sum(512 + padded(v["size"]) for v in scan_meta[code].values())
    if not 0 <= ARCHIVE_SIZES["scan"] - offset <= 10240:
        raise ValueError("Scan archive directory accounting mismatch")
    return offsets


def walk_tar_members(kind, code, meta, start_offset, stop_names=None, max_extra=18):
    """Index TAR members starting from existing v4 prefix (for photo/templates) or dir start."""
    cache = DEV_ROOT / "indices" / f"{kind}_{code}_index.json"
    cache.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    if cache.exists():
        rows = json.loads(cache.read_text(encoding="utf-8"))
        if stop_names and stop_names <= {r["filename"] for r in rows}:
            return {r["filename"]: r for r in rows}

    if not rows and kind in ("photo", "templates"):
        v4 = V4_DIR / f"{kind}_{code}_index.json"
        if v4.exists():
            rows = json.loads(v4.read_text(encoding="utf-8"))

    if rows:
        last = rows[-1]
        offset = last["offset"] + padded(last["bytes"])
    else:
        raw_dir = read_retry(TAR_PATHS[kind], start_offset, 512)
        dname, dsize = header(raw_dir)
        if dname.rstrip("/") != f"images/{code}" or dsize != 0:
            raise ValueError(f"Unexpected {kind} directory header for {code}: {dname}")
        offset = start_offset + 512

    seen = {r["filename"] for r in rows}
    steps = 0
    while len(rows) < 100:
        if stop_names and stop_names <= seen:
            break
        if stop_names is None and steps >= max_extra:
            break
        raw = read_retry(TAR_PATHS[kind], offset, 512)
        name, size = header(raw)
        path = PurePosixPath(name)
        if path.parts[:2] != ("images", code) or path.name not in meta or size != meta[path.name]["size"]:
            raise ValueError(f"{kind} TAR header mismatch at {code}: {name} ({size})")
        rows.append({
            "filename": path.name,
            "bytes": size,
            "offset": offset + 512,
            "header_sha256": sha_bytes(raw),
        })
        seen.add(path.name)
        offset += 512 + padded(size)
        steps += 1
        if steps > 100:
            break

    cache.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    return {r["filename"]: r for r in rows}


def camera_condition(stem):
    n = int(stem)
    if n < 20:
        return "projective_distortions"
    return ["text_documents", "keyboard", "outdoors", "table", "highlight",
            "low_lighting", "low_lighting", "cloth"][n // 10 - 2]


def acquire_code(job):
    code, photo_meta, scan_meta, tmpl_meta, p_start, s_start, t_start, exposed_ids = job
    p_idx = walk_tar_members("photo", code, photo_meta, p_start, stop_names=None, max_extra=15)
    t_idx = walk_tar_members("templates", code, tmpl_meta, t_start, stop_names=None, max_extra=15)
    common_names = sorted(
        (set(p_idx) & set(t_idx)),
        key=lambda fn: hashlib.sha256(f"{SEED}/midv2020/{code}/{Path(fn).stem}".encode()).hexdigest(),
    )
    unexposed = [
        fn for fn in common_names
        if f"midv2020/{code}/{Path(fn).stem}" not in exposed_ids
    ]
    if len(unexposed) < 3:
        # Extend indexing deterministically if needed.
        p_idx = walk_tar_members("photo", code, photo_meta, p_start, stop_names=None, max_extra=30)
        t_idx = walk_tar_members("templates", code, tmpl_meta, t_start, stop_names=None, max_extra=30)
        unexposed = [
            fn for fn in sorted(
                (set(p_idx) & set(t_idx)),
                key=lambda fn: hashlib.sha256(f"{SEED}/midv2020/{code}/{Path(fn).stem}".encode()).hexdigest(),
            )
            if f"midv2020/{code}/{Path(fn).stem}" not in exposed_ids
        ]
    chosen = unexposed[:3]
    if len(chosen) != 3:
        raise ValueError(f"Could not find 3 unexposed candidates for {code}")

    s_idx = walk_tar_members("scan", code, scan_meta, s_start, stop_names=set(chosen))
    rows = []
    for fn in chosen:
        pid = f"midv2020/{code}/{Path(fn).stem}"
        # Template dimensions from bounded prefix
        t_entry = t_idx[fn]
        prefix = None
        for limit in (8192, 65536, 262144, 1048576):
            prefix = read_retry(TAR_PATHS["templates"], t_entry["offset"], min(limit, t_entry["bytes"]))
            try:
                with Image.open(io.BytesIO(prefix)) as im:
                    tw, th = im.size
                break
            except OSError:
                if limit == 1048576:
                    raise

        for mode, entry, ann_map in (
            ("scan", s_idx[fn], scan_meta),
            ("photo", p_idx[fn], photo_meta),
        ):
            dest = DEV_ROOT / mode / code / fn
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                raw = dest.read_bytes()
                if len(raw) != entry["bytes"]:
                    raise ValueError(f"Cached {mode} size mismatch for {pid}")
            else:
                raw = read_retry(TAR_PATHS[mode], entry["offset"], entry["bytes"])
                if len(raw) != entry["bytes"]:
                    raise ValueError(f"Downloaded {mode} size mismatch for {pid}")
                with Image.open(io.BytesIO(raw)) as im:
                    im.verify()
                dest.write_bytes(raw)

            geom = displayed_geometry(dest)
            ann = ann_map[fn]
            s_attr = next(
                v["shape_attributes"] for v in ann["regions"]
                if v["region_attributes"]["field_name"] == "doc_quad"
            )
            quad = [list(p) for p in zip(s_attr["all_points_x"], s_attr["all_points_y"])]
            if len(quad) != 4:
                raise ValueError(f"Unexpected doc_quad for {pid} {mode}")
            fields = fields_for(code, fn, quad, [tw, th], {code: tmpl_meta})
            rows.append({
                "physical_document_id": pid,
                "document_type": code,
                "capture_modality": mode,
                "image_path": dest.as_posix(),
                "quad": quad,
                "displayed_dimensions": [geom["width"], geom["height"]],
                "template_dimensions": [tw, th],
                "fields": fields,
                "sha256": sha_bytes(raw),
                "archive_member_offset": entry["offset"],
                "ground_truth_reference": f"templates.tar/annotations/{code}.json#{fn}",
                "MRZ_applicability": all(k in {f["author_key"] for f in fields} for k in ("mrz_line0", "mrz_line1")),
                "field_category": [f["author_key"] for f in fields],
                "capture_condition": "upright_flatbed" if mode == "scan" else camera_condition(Path(fn).stem),
                "exposure_status": "unexposed_in_checked_local_inventories",
                "split_assignment": "development_independent",
            })
    print(f"ACQUIRED {code}: 3 IDs (6 captures)", flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()

    DEV_ROOT.mkdir(parents=True, exist_ok=True)
    _, unexposed_list = audit_exposure()
    photos, p_start = annotations(DATA / "head.bin")
    templates, t_start = annotations(DATA / "template_head.bin")
    scans, s_start = annotations(Path("research/evidence_contract/local/g13/scan_head.bin"))

    all_ids = {f"midv2020/{k}/{Path(fn).stem}" for k in photos for fn in photos[k]}
    exposed_ids = all_ids - set(unexposed_list)

    p_dirs = json.loads((DATA / "photo_directory_offsets.json").read_text())
    t_dirs = json.loads((DATA / "templates_directory_offsets.json").read_text())
    s_dirs = scan_dir_offsets(scans, s_start)

    jobs = [
        (code, photos[code], scans[code], templates[code], p_dirs[code], s_dirs[code], t_dirs[code], exposed_ids)
        for code in sorted(photos)
    ]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = [r for group in pool.map(acquire_code, jobs) for r in group]

    rows.sort(key=lambda r: (r["physical_document_id"], r["capture_modality"]))
    manifest = DEV_ROOT / "dev_captures.jsonl"
    output = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode("utf-8")
    manifest.write_bytes(output)
    ids = sorted({r["physical_document_id"] for r in rows})
    print(json.dumps({
        "acquired_ids": len(ids),
        "acquired_captures": len(rows),
        "overlap_with_exposed": len(set(ids) & exposed_ids),
        "manifest_sha256": sha_bytes(output),
        "selected_ids_sha256": sha_bytes(json.dumps(ids).encode()),
    }, indent=2))


if __name__ == "__main__":
    main()
