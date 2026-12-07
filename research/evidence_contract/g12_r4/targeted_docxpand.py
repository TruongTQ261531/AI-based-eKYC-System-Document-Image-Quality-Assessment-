"""Bounded image-access probe and matched split design. No model execution."""

import argparse
from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import platform
import tarfile
import urllib.request

from audit_docxpand_split import LIMIT as EARLIER_LIMIT, MEMBERS, PREFIX, labels, records, stem
from audit_split_coverage import keys_for
from probe_docxpand import CRITICAL, URL, geometry

LIMIT = 96 * 1024 * 1024
SEED = "docxpand-overlap-matched/v1"
IMAGE_LIMIT = 24


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_original(stream):
    rows, images = {}, {}
    for record in records(stream):
        uid = record["_id"]
        root, side = stem(uid)
        ann, = record["annotations"]
        template, labelled_side = stem(ann["template"])
        scene = ann["scene_image"]
        path = PurePosixPath(record["filename"])
        if uid in rows or path in images or path.is_absolute() or ".." in path.parts:
            raise ValueError("Ambiguous document or image key")
        if side != labelled_side or not scene:
            raise ValueError("Absent scene or inconsistent template side")
        fields = ann["fields"].get(side, {})
        mask = {
            key: digest(fields[key]["value"].strip().encode())
            for key in CRITICAL if key in fields and isinstance(fields[key].get("value"), str)
            and fields[key]["value"].strip() and geometry(fields[key].get("position")) == "inside"
        }
        rows[uid] = root, side, template, scene, mask
        images[path] = uid, geometry(ann.get("position")) == "inside"
    return rows, images


def fixed_test_design(splits):
    rows = splits["all"]
    train, val, test = (set(splits[tag]) for tag in ("train", "val", "test"))
    if sum(map(len, (train, val, test))) != len(train | val | test) or train | val | test != set(rows):
        raise ValueError("Published membership does not partition all rows")
    if any(splits[tag][uid] != rows[uid] for tag in ("train", "val", "test") for uid in splits[tag]):
        raise ValueError("Published split fields do not match original records")

    def purge(partition, protected):
        docs, scenes = (keys_for(protected, rows, i) for i in (0, 3))
        return {uid for uid in partition if rows[uid][0] not in docs and rows[uid][3] not in scenes}

    strict_train = purge(train, test)
    strict_val = purge(val, test | strict_train)
    test_docs = keys_for(test, rows, 0)
    forbidden_docs = keys_for(strict_val, rows, 0)
    forbidden_scenes = keys_for(strict_val | test, rows, 3)
    eligible = {uid for uid in train - strict_train if rows[uid][0] in test_docs - forbidden_docs
                and rows[uid][3] not in forbidden_scenes}
    counts = Counter(rows[uid][0] for uid in strict_train)
    if len({rows[uid][0] for uid in eligible}) != len(eligible):
        raise ValueError("Multiple exposure rows from the same document")
    donors = {uid for uid in strict_train if counts[rows[uid][0]] == 1}

    def by_stratum(ids, match_scene):
        groups = defaultdict(list)
        for uid in ids:
            _, side, template, scene, fields = rows[uid]
            key = (template, side, tuple(sorted(fields)), scene if match_scene else "")
            groups[key].append(uid)
        return groups

    def order(uid):
        return digest(f"{SEED}\0{uid}".encode()), uid

    def splits_digest(arm_train, arm_val):
        return digest(json.dumps([sorted(arm_train), sorted(arm_val), sorted(test)],
                                 separators=(",", ":")).encode())

    def matched_arm(match_scene):
        wanted = by_stratum(eligible, match_scene)
        available = by_stratum(donors, match_scene)
        add, remove = set(), set()
        for key in wanted.keys() & available.keys():
            n = min(len(wanted[key]), len(available[key]))
            add.update(sorted(wanted[key], key=order)[:n])
            remove.update(sorted(available[key], key=order)[:n])
        arm = strict_train - remove | add
        cover = lambda ids: Counter({k: len(v) for k, v in by_stratum(ids, match_scene).items()})
        scene_counts = lambda ids: Counter(rows[uid][3] for uid in ids)
        train_docs = keys_for(arm, rows, 0)
        if (len(arm) != len(strict_train) or cover(arm) != cover(strict_train)
                or len(train_docs) != len(counts) or train_docs & forbidden_docs
                or keys_for(arm, rows, 3) & forbidden_scenes
                or train_docs & test_docs != keys_for(add, rows, 0)):
            raise ValueError("Matched arm changed a protected property")
        if match_scene and scene_counts(arm) != scene_counts(strict_train):
            raise ValueError("Exact scene counts changed")
        test_exposed = test_docs & train_docs
        before, after = scene_counts(strict_train), scene_counts(arm)
        return {
            "train_rows": len(arm), "validation_rows": len(strict_val), "test_rows": len(test),
            "replaced_train_rows": len(add), "exposed_test_documents": len(test_exposed),
            "exposed_test_rows": sum(rows[uid][0] in test_exposed for uid in test),
            "exact_strata": len(wanted.keys() & available.keys()),
            "changed_training_scene_counts": sum(before[s] != after[s] for s in before.keys() | after.keys()),
            "membership_sha256": splits_digest(arm, strict_val),
        }

    return {
        "seed": SEED,
        "published": {"train_rows": len(train), "validation_rows": len(val), "test_rows": len(test),
                      "membership_sha256": splits_digest(train, val)},
        "strict": {"train_rows": len(strict_train), "validation_rows": len(strict_val),
                   "test_rows": len(test), "membership_sha256": splits_digest(strict_train, strict_val)},
        "eligible_exposure_rows": len(eligible), "singleton_donors": len(donors),
        "matched_same_scene": matched_arm(True),
        "matched_without_scene": matched_arm(False),
    }


def image_path(member):
    parts = PurePosixPath(member.name).parts
    if len(parts) >= 4 and parts[1] == "images" and ".." not in parts:
        return PurePosixPath(*parts[2:])
    return None


def probe(data):
    if len(data) != LIMIT or digest(data[:EARLIER_LIMIT]) != PREFIX:
        raise ValueError("Pinned 48 MiB prefix or requested length differs")
    splits, available = {}, {}
    inventory, documents, scenes = [], set(), set()
    image_headers = matched_headers = 0
    stop = "end of archive"
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r|gz") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                path = PurePosixPath(member.name)
                tag = MEMBERS.get(path.name)
                if path.parts[1:2] == ("labels",):
                    inventory.append({"tree": "labels", "suffix": path.suffix, "bytes": member.size,
                                      "header_offset_uncompressed": member.offset})
                    if tag in splits or tag is None:
                        continue
                    if tag == "all":
                        splits[tag], available = load_original(archive.extractfile(member))
                    else:
                        splits[tag] = labels(archive.extractfile(member))
                    continue
                relative = image_path(member)
                if relative is None or relative.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                    continue
                image_headers += 1
                if relative not in available:
                    continue
                matched_headers += 1
                uid, valid_quad = available[relative]
                doc, _, _, scene, fields = splits["all"][uid]
                if not valid_quad or len(fields) != len(CRITICAL) or doc in documents or scene in scenes:
                    continue
                if member.size > 8 * 1024 * 1024:
                    continue
                image = archive.extractfile(member).read()
                if len(image) != member.size:
                    raise ValueError("Incomplete image body")
                documents.add(doc)
                scenes.add(scene)
                if len(documents) == IMAGE_LIMIT:
                    stop = "document cap reached"
                    break
    except (tarfile.ReadError, EOFError):
        stop = "bounded compressed prefix ended"
    if set(splits) != {"all", "train", "val", "test"}:
        raise ValueError("Original classification split not fully available")
    if tuple(len(splits[tag]) for tag in ("all", "train", "val", "test")) != (24994, 18153, 3395, 3446):
        raise ValueError("Published split sizes differ")
    return {
        "stop": stop, "label_headers": inventory, "document_image_headers": image_headers,
        "exact_filename_matches": matched_headers, "eligible_image_bodies": len(documents),
        "fixed_test_design": fixed_test_design(splits),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--local-prefix-if-eligible", type=Path)
    args = parser.parse_args()
    request = urllib.request.Request(URL, headers={
        "Range": f"bytes=0-{LIMIT-1}", "Accept-Encoding": "identity",
    })
    with urllib.request.urlopen(request, timeout=45) as response:
        returned_range = response.headers.get("Content-Range")
        if response.status != 206 or not (returned_range or "").startswith(f"bytes 0-{LIMIT-1}/"):
            raise ValueError("HTTP range contract was not honored")
        data = response.read(LIMIT)
    result = probe(data)
    if result["eligible_image_bodies"] and args.local_prefix_if_eligible:
        with args.local_prefix_if_eligible.open("xb") as local_prefix:
            local_prefix.write(data)
    summary = {
        "schema": "g12-r4-targeted-docxpand/1",
        "release_asset": URL, "http_status": 206, "content_range": returned_range,
        "prefix_bytes": len(data), "prefix_sha256": digest(data), "python": platform.python_version(),
        "pinned_earlier_prefix_sha256": PREFIX, "reader_calls": 0, "training_fits": 0, **result,
    }
    args.receipt.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
