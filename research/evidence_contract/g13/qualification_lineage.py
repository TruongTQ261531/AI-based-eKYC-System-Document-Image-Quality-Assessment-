"""Resolve the development roster and supplement its image-content corroboration."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

from .acquire_dev_panel import DATA, DEV_ROOT, SEED, V4_DIR, annotations
from .exposure_audit import audit_exposure, extract_midv_ids
from .qualification import records
from .run_modular import LOCAL, digest
from .verify_inputs import content_patch, correlation


def indexed(kind, code):
    filename = f"{kind}_{code}_index.json"
    prior = json.loads((V4_DIR / filename).read_bytes())
    acquired = json.loads((DEV_ROOT / "indices" / filename).read_bytes())
    if len(prior) != 12 or len(acquired) != 27 or acquired[:12] != prior:
        raise ValueError("Bounded historical index prefix has changed")
    return {r["filename"]: r for r in acquired}


def field_patch(r, img):
    q = np.float32(r["quad"])
    dest = np.float32([[0, 0], [119, 0], [119, 47], [0, 47]])
    mapped = cv2.warpPerspective(img, cv2.getPerspectiveTransform(q, dest), (120, 48)).astype(np.float32)
    return mapped - cv2.GaussianBlur(mapped, (0, 0), 2)


def field_match(scan, photo):
    common = set(scan) & set(photo)
    return float(np.median([correlation(scan[k], photo[k]) for k in common]))


def run():
    cv2.setNumThreads(2)
    exposures, unexposed = audit_exposure()
    allowed = set(unexposed)
    photos, _ = annotations(DATA / "head.bin")
    templates, _ = annotations(DATA / "template_head.bin")
    scans, _ = annotations(LOCAL / "scan_head.bin")
    expected = set()
    for code in photos:
        joined = indexed("photo", code).keys() & indexed("templates", code).keys()
        pool = {f"midv2020/{code}/{Path(name).stem}" for name in joined}
        ordered = sorted(pool & allowed, key=lambda p: hashlib.sha256(f"{SEED}/{p}".encode()).hexdigest())
        expected.update(ordered[:3])
    data = records("dev30")
    observed = {r["physical_document_id"] for r in data}
    if expected != observed or len(expected) != 30:
        raise ValueError("Manifest differs from the bounded-index selection rule")
    by_type = defaultdict(lambda: defaultdict(dict))
    for r in data:
        identity, kind, mod = (r[k] for k in ("physical_document_id", "document_type", "capture_modality"))
        path = Path(r["image_path"])
        filename = path.name
        table = photos if mod == "photo" else scans
        if digest(path) != r["sha256"] or path.stat().st_size != table[kind][filename]["size"]:
            raise ValueError("Capture integrity mismatch")
        index = json.loads((DEV_ROOT / "indices" / f"{mod}_{kind}_index.json").read_bytes())
        entry, = [e for e in index if e["filename"] == filename]
        if entry["offset"] != r["archive_member_offset"] or len(entry["header_sha256"]) != 64:
            raise ValueError("Capture archive provenance mismatch")
        quad, = [x["shape_attributes"] for x in table[kind][filename]["regions"]
                 if x["region_attributes"]["field_name"] == "doc_quad"]
        if list(map(list, zip(quad["all_points_x"], quad["all_points_y"]))) != r["quad"]:
            raise ValueError("Author quadrilateral differs from the manifest")
        img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if list(img.shape[1::-1]) != r["displayed_dimensions"]:
            raise ValueError("Capture geometry differs from the display frame")
        portrait = content_patch(r, templates[kind][filename], img)
        fields = {f["author_key"]: field_patch(f, img) for f in r["fields"]
                  if f["author_key"] in ("number", "birth_date", "expiry_date", "name", "surname")}
        by_type[kind][identity][mod] = (portrait, fields)
    total_p, total_f, both = 0, 0, 0
    for cohort in by_type.values():
        for identity, pair in cohort.items():
            p, f = pair["scan"]
            real_p, real_f = pair["photo"]
            p_ok = all(correlation(p, real_p) > correlation(p, q["photo"][0])
                       for other, q in cohort.items() if other != identity)
            f_ok = all(field_match(f, real_f) > field_match(f, q["photo"][1])
                       for other, q in cohort.items() if other != identity)
            total_p += p_ok
            total_f += f_ok
            both += not p_ok and f_ok
    adapter_data = json.loads((DATA.parent / "vlm_lora_v2_r2" / "samples.json").read_bytes())
    training = extract_midv_ids([r for r in adapter_data if r["role"] == "train" and r["variant"] == "partial"])
    original_ids = {r["physical_document_id"] for r in records("pilot20")}
    return dict(
        historical_exposure_count=exposures["known_exposed_or_cached_ids"],
        verified_selected_ids=len(expected), verified_archive_captures=len(data),
        selected_ids_sha256=hashlib.sha256(json.dumps(sorted(observed)).encode()).hexdigest(),
        manifest_sha256=digest(DEV_ROOT / "dev_captures.jsonl"),
        author_metadata_pairing=30, portrait_strict_wins=total_p, text_patch_strict_wins=total_f,
        text_patch_wins_among_portrait_failures=both, neither_content_check_won=30-total_p-both,
        vlm_partial_training_overlap={"pilot20": len(original_ids & training), "dev30": len(observed & training)},
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
