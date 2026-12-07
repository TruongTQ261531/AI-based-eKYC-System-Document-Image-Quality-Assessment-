"""Audit the G13 development panel and saved captures without emitting per-ID data."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from research.g13_acquire import DATA, PRIVATE, annotations
from .pilot import refs
from .vlm import frozen_configuration, raw_path


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def content_patch(record, template, img):
    """Project the publisher's mock portrait rectangle into the capture."""
    w, h = record["template_dimensions"]
    transforms = cv2.getPerspectiveTransform(
        np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]]),
        np.float32(record["quad"]),
    )
    portrait, = [r["shape_attributes"] for r in template["regions"]
                 if r["region_attributes"]["field_name"] == "photo"]
    x, y, width, height = (portrait[k] for k in ("x", "y", "width", "height"))
    rect = np.float32([[[x, y], [x + width, y], [x + width, y + height], [x, y + height]]])
    source = cv2.perspectiveTransform(rect, transforms)[0]
    warp = cv2.getPerspectiveTransform(source, np.float32([[0, 0], [95, 0], [95, 95], [0, 95]]))
    patch = cv2.warpPerspective(img, warp, (96, 96)).astype("float32")
    return patch - cv2.GaussianBlur(patch, (0, 0), 3)


def correlation(scan, photo):
    return float(cv2.matchTemplate(photo, scan[10:-10, 10:-10], cv2.TM_CCOEFF_NORMED).max())


def verify(modular):
    cv2.setNumThreads(2)
    manifest = PRIVATE / "captures.jsonl"
    records = [json.loads(line) for line in manifest.read_bytes().splitlines()]
    historic = read("research/results/external_midv2020/run.json")
    camera = {r["uid"]: r["image_sha256"] for r in historic["selection"]}
    metadata = [annotations(p)[0] for p in
                (PRIVATE / "scan_head.bin", DATA / "head.bin", DATA / "template_head.bin")]
    keys = [{(kind, filename) for kind, j in a.items() for filename in j} for a in metadata]
    common = set.intersection(*keys)
    templates = metadata[-1]
    manifest_hash = sha(manifest)
    mod_config = read(modular / "run.json")
    if mod_config["files"]["captures.jsonl"] != manifest_hash:
        raise ValueError("Modular manifest hash mismatch")
    vlm_config = read(PRIVATE / "vlm_base_raw/config.json")
    if vlm_config != frozen_configuration():
        raise ValueError("VLM configuration mismatch")

    groups = defaultdict(dict)
    spec_by_id = {}
    counts = Counter()
    seen_hashes = set()
    source_files = Counter()
    for i, r in enumerate(records):
        mode, kind, identity = (r[k] for k in ("capture_modality", "document_type", "physical_document_id"))
        path = Path(r["image_path"])
        if ((kind, path.name) not in common or identity != f"midv2020/{kind}/{path.stem}"
                or mode not in ("scan", "photo") or mode in groups[(kind, identity)]
                or r["split_assignment"] != "development_pilot"):
            raise ValueError("Unexpected pilot membership")
        image_sha = sha(path)
        if image_sha != r["sha256"] or image_sha in seen_hashes:
            raise ValueError("Image hash mismatch or duplicate")
        seen_hashes.add(image_sha)
        source_files[mode] += path.stat().st_size
        if mode == "photo" and camera[identity] != image_sha:
            raise ValueError("Camera bytes differ from the historical diagnostic")
        checkpoints = [modular / f"{i:03d}_{arm}.json" for arm in ("predicted", "oracle")]
        checkpoints.append(raw_path(identity, mode))
        if any(read(p)["image_sha256"] != image_sha for p in checkpoints):
            raise ValueError("Configurations saw different input images")
        img = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if img is None or list(img.shape[1::-1]) != r["displayed_dimensions"]:
            raise ValueError("Source quad and decoded image use different display frames")
        gt = refs(r)
        counts.update(gt.keys())
        if spec_by_id.setdefault(identity, gt) != gt:
            raise ValueError("Eligible reference differs across captures")
        mrz = [f["value"] for f in r["fields"] if f["author_key"] in ("mrz_line0", "mrz_line1")]
        if r["MRZ_applicability"] != (len(mrz) == 2 and all(len(line) == 44 for line in mrz)):
            raise ValueError("MRZ applicability inconsistent with annotated format")
        counts["td3_captures"] += r["MRZ_applicability"]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        groups[kind, identity][mode] = content_patch(r, templates[kind][path.name], gray)

    by_kind = defaultdict(list)
    for (kind, identity), pair in groups.items():
        if set(pair) != {"scan", "photo"}:
            raise ValueError("Incomplete pair")
        by_kind[kind].append(pair)
    if set(spec_by_id) != set(camera) or len(by_kind) != 10:
        raise ValueError("Incomplete historical pilot roster")

    content_wins = 0
    for pairs in by_kind.values():
        a, b = pairs
        content_wins += sum(correlation(x["scan"], x["photo"]) > correlation(x["scan"], y["photo"])
                            for x, y in ((a, b), (b, a)))

    # Count only source inventories, without viewing historical model predictions.
    candidates = {f"midv2020/{kind}/{Path(filename).stem}" for kind, filename in common}
    indexed_exposure = set(camera)
    source_counts = {}
    for filename in ("recovery_v4/midv_samples.json", "vlm_lora_v2/sources.json",
                     "source_visibility_v3/samples.json", "hard_pairs_v1/sources.json"):
        rows = read(DATA.parent / filename)
        ids = {r.get("physical_id") for r in rows} & candidates
        source_counts[filename] = len(ids)
        indexed_exposure.update(ids)
    return dict(
        author_metadata_candidate_ids=len(common), metadata_ids_by_type=dict(Counter(k for k, _ in common)),
        known_previously_used_or_cached_ids=len(indexed_exposure),
        candidate_ids_without_overlap_in_checked_inventories=len(common) - len(indexed_exposure),
        confirmed_unexposed_ids=0, audited_exposure_inventory_counts=source_counts,
        pilot_ids=len(spec_by_id), pilot_captures=len(records), attrition=0,
        content_check_matched_beats_same_type_other=content_wins, content_check_total=len(groups),
        same_input_checks=len(records) * 3, pilot_capture_field_counts=dict(counts),
        captured_image_bytes=dict(source_files), manifest_sha256=manifest_hash,
        source_metadata_sha256={p.name: sha(p) for p in
                                (PRIVATE / "scan_head.bin", DATA / "head.bin", DATA / "template_head.bin")},
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modular", type=Path)
    print(json.dumps(verify(parser.parse_args().modular), indent=2, sort_keys=True))
