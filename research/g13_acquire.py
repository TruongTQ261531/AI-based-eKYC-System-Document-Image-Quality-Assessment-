"""Recover the predeclared 20 exposed MIDV pairs from bounded author TAR members."""
import argparse
import hashlib
import json
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image
from research.external_midv2020 import header, padded
from research.recovery_acquire import read_retry
from research.v2_acquire import fields_for

DATA = Path("research/data/midv2020")
PRIVATE = Path("research/evidence_contract/local/g13")
ARCHIVE = "/midv-2020/dataset/scan_upright.tar"
LICENSE_SHA = "3b6bc8eb8a4a6bba41619051803991d9de949f7f722eee30bc0954c7b38aed7d"
README_SHA = "02b2b1b562a97c6cfec9cc2986dc55dd711ef20b92454150a072815373d07eb4"
ARCHIVE_BYTES = 1149143040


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


def digest(data):
    return hashlib.sha256(data).hexdigest()


def put(path, content):
    path.parent.mkdir(exist_ok=True, parents=True)
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f"Refusing to replace existing receipt or image at {path}")
    else:
        path.write_bytes(content)


def get_block(code, start, records, meta, allow_fetch):
    # The photo archive supplies an order hypothesis. Check every selected
    # header, size and full path against the *scan* TAR before joining.
    length = 512 + sum(512 + padded(meta[row["filename"]]["size"]) for row in records)
    block_path = PRIVATE / "blocks" / (code + ".bin")
    if block_path.exists():
        raw = block_path.read_bytes()
    elif allow_fetch:
        raw = read_retry(ARCHIVE, start, length)
    else:
        raise FileNotFoundError("Use --fetch to populate the private pilot cache")
    if len(raw) != length or header(raw[:512])[0].rstrip("/") != "images/" + code:
        raise ValueError("Scan directory order differs from the verified photo archive")
    position = 512
    members = []
    for row in records:
        name, size = header(raw[position:position + 512])
        filename = row["filename"]
        if name != f"images/{code}/{filename}" or size != meta[filename]["size"]:
            raise ValueError("Selected scan member and photo key do not match")
        image = raw[position + 512:position + 512 + size]
        target = PRIVATE / "scans" / code / filename
        put(target, image)
        members.append((target, start + position + 512, digest(image)))
        position += 512 + padded(size)
    put(block_path, raw)
    return members


def condition(stem):
    n = int(stem)
    if n < 20:
        return "projective_distortions"
    return ["text_documents", "keyboard", "outdoors", "table", "highlight",
            "low_lighting", "low_lighting", "cloth"][n // 10 - 2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    source = Path("research/evidence_contract/local/d10_20261123")
    for name, expected in [("license", LICENSE_SHA), ("readme", README_SHA)]:
        if digest((source / f"ftp-midv2020-{name}.txt").read_bytes()) != expected:
            raise ValueError("Publisher document hash changed")
    head = PRIVATE / "scan_head.bin"
    if not head.exists() and args.fetch:
        put(head, read_retry(ARCHIVE, 0, 1048576))
    meta, offset = annotations(head)
    templates, _ = annotations(DATA / "template_head.bin")
    photos, _ = annotations(DATA / "head.bin")
    selected = json.loads((DATA / "selection.json").read_bytes())
    if len(selected) != 20 or len({(r["code"], r["filename"]) for r in selected}) != 20:
        raise ValueError("Legacy pilot selection must have 20 unique source keys")
    photo_order = json.loads((DATA / "photo_directory_offsets.json").read_bytes())
    jobs = []
    for code in sorted(meta, key=photo_order.get):
        records = [r for r in selected if r["code"] == code]
        if len(records) != 2:
            raise ValueError("Expected two exposed photos per type")
        jobs.append((code, offset, records))
        offset += 512 + sum(512 + padded(v["size"]) for v in meta[code].values())
    if not 0 <= ARCHIVE_BYTES - offset <= 10240:
        raise ValueError("All scan metadata sizes must account for the archive")

    def process(job):
        code, start, records = job
        rows = []
        for r, (scan, scan_offset, scan_hash) in zip(records, get_block(code, start, records, meta[code], args.fetch)):
            filename = r["filename"]
            pid = "midv2020/" + code + "/" + Path(filename).stem
            photo = DATA / code / filename
            for mode, path, annotation, source_hash, data_offset in [
                ("scan", scan, meta[code][filename], scan_hash, scan_offset),
                ("photo", photo, photos[code][filename], r["image_sha256"], r["data_offset"])
            ]:
                if digest(path.read_bytes()) != source_hash or annotation["size"] != path.stat().st_size:
                    raise ValueError("Source integrity mismatch")
                with Image.open(path) as image:
                    width, height = image.size
                    if image.getexif().get(274, 1) in (5, 6, 7, 8):
                        width, height = height, width
                    image.verify()
                s, = [v["shape_attributes"] for v in annotation["regions"]
                      if v["region_attributes"]["field_name"] == "doc_quad"]
                quad = [list(p) for p in zip(s["all_points_x"], s["all_points_y"])]
                # MIDV photos can be partially out of frame.
                if len(quad) != 4 or (mode == "photo" and quad != r["gt"]):
                    raise ValueError("Author quadrilateral mismatch")
                fields = fields_for(code, filename, quad, r["template_dimensions"], templates)
                rows.append(dict(physical_document_id=pid, document_type=code,
                    capture_modality=mode, image_path=path.as_posix(), quad=quad,
                    displayed_dimensions=[width,height], template_dimensions=r["template_dimensions"],
                    fields=fields, sha256=source_hash, archive_member_offset=data_offset,
                    ground_truth_reference=f"templates.tar/annotations/{code}.json#{filename}",
                    MRZ_applicability=all(k in {f["author_key"] for f in fields} for k in ["mrz_line0","mrz_line1"]),
                    field_category=[f["author_key"] for f in fields],
                    capture_condition="upright_flatbed" if mode=="scan" else condition(Path(filename).stem),
                    exposure_status="previously_exposed_external_diagnostic",
                    split_assignment="development_pilot"))
        return rows

    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = [r for group in pool.map(process, jobs) for r in group]
    rows.sort(key=lambda r:(r["physical_document_id"],r["capture_modality"]))
    output = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode("utf-8")
    put(PRIVATE / "captures.jsonl", output)
    print("Verified captures",len(rows),"physical IDs",len(rows)//2,"manifest SHA256",digest(output))


if __name__ == "__main__":
    main()
