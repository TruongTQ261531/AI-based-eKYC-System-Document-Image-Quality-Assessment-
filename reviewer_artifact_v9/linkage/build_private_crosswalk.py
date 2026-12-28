"""Freeze the full M20 eligible roster-to-field join in a private operator directory."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

SOURCES = ("confirmatory_lock.json", "roster.json", "m20_metadata.json",
           "reader_rapid_v5.json", "reader_pp_v6.json")
OWNERS = {"shared": ("rapid_v5", "pp_v6"), "rapid-v5_only": ("rapid_v5",),
          "pp-v6_only": ("pp_v6",)}
CUTS = ("rapid-v5", "pp-v6-medium")
HERE = Path(__file__).resolve().parent


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def private_dir(path):
    path = path.resolve(strict=True)
    require(not any((p / ".git").exists() for p in [path, *path.parents]),
            "Choose a private non-repository workspace")
    require(not path.is_relative_to(HERE.parent), "Keep private inputs outside the reviewer copy")
    return path


def keys(roster, meta, design):
    """Project existing keys only. Never inspect predictions, scores or correctness here."""
    records = {}
    ids = defaultdict(set)
    types = {}
    for i, r in enumerate(roster):
        pid, kind, mode = (r[k] for k in ("physical_document_id", "document_type", "capture_modality"))
        require(mode in ("photo","scan") and mode not in ids[pid], "DUPLICATE or unknown modality")
        ids[pid].add(mode)
        require(types.setdefault(pid, kind) == kind, "CONFLICT in physical-ID types")
        records[i] = pid, kind, mode
    require(all(len(v) == 2 for v in ids.values()) and Counter(types.values()) == design["ids_by_type"],
            "Incomplete or unbalanced roster")
    require(len(records) == meta["sha_matches"] == design["captures"], "View check count differs")
    eligible = {}
    seen = set()
    for cap in meta["capture_meta"]:
        i = cap["capture_idx"]
        require(i not in seen and cap["split"] == "conf", "DUPLICATE or wrong split")
        seen.add(i)
        require(records.get(i) == (cap["physical_id"], cap["document_type"], cap["modality"]),
                "CONFLICT in capture provenance")
        for role in cap["eligible_roles"]:
            require((i, role) not in eligible, "DUPLICATE role")
            eligible[i, role] = records[i]
    require(seen == set(records) and len(eligible) == design["eligible_fields"], "Incomplete role roster")
    pool = defaultdict(list)
    for pos, field in enumerate(meta["field_records"]):
        require(field["fidx"] == pos, "DUPLICATE or non-positional crop ID")
        if field["split"] == "dev":
            continue
        k = field["capture_idx"], field["role"]
        require(field["split"] == "conf" and k in eligible and
                eligible[k] == (field["physical_id"], field["document_type"], field["modality"]),
                "CONFLICT in field provenance")
        owner = field["box_owner"]
        require(owner in OWNERS, "Unknown box owner")
        for reader in OWNERS[owner]:
            pool[k, reader].append((pos, owner))
    links = []
    for k, (pid, kind, mode) in sorted(eligible.items()):
        for reader in OWNERS["shared"]:
            options = pool[k, reader]
            unique = len(options) == 1
            crop, owner = options[0] if unique else (None, None)
            links.append(dict(physical_id=pid, capture_id=k[0], document_type=kind, modality=mode,
                              field_role=k[1], reader=reader, detection_id=None, crop_id=crop,
                              shared_box_id=crop if owner == "shared" else None, box_owner=owner,
                              source_record_id=k[0], linkage_source="locked roster + metadata fidx",
                              candidate_count=len(options), linkage_status="UNIQUE_INDEPENDENT_LINK" if unique
                              else "AMBIGUOUS" if options else "MISSING"))
    return links


def freeze(path):
    path = private_dir(path)
    pins = {f: digest(path/f) for f in SOURCES}
    require(pins[SOURCES[0]] == read(HERE.parent/"threshold/locked_inputs.json")["lock_sha256"],
            "Unrecognized lock bytes")
    design = read(path/SOURCES[0])["enrollment"]
    require(pins[SOURCES[1]] == design["roster_sha256"], "Roster is not pinned")
    links = keys(read(path/SOURCES[1]), read(path/SOURCES[2]), design)
    manifest = dict(inputs=pins, links=links)
    frozen = path/"private_manifest.json"
    with frozen.open("x", encoding="utf-8") as out:
        json.dump(manifest, out, sort_keys=True, allow_nan=False)
    return dict(receipt=digest(frozen), statuses=Counter(r["linkage_status"] for r in links))


def verify(path, receipt):
    path = private_dir(path)
    frozen = path/"private_manifest.json"
    require(digest(frozen) == receipt, "Need original trusted freeze receipt")
    saved = read(frozen)
    require(saved["inputs"] == {f:digest(path/f) for f in SOURCES}, "Changed private inputs")
    lock = read(path/SOURCES[0])
    meta = read(path/SOURCES[2])
    links = saved["links"]
    require(links == keys(read(path/SOURCES[1]), meta, lock["enrollment"]), "Inconsistent frozen links")
    readers = []
    for fn, reader in zip(SOURCES[3:], OWNERS["shared"], strict=True):
        batch = read(path/fn)
        rows = batch["per_field"]
        require(batch["reader"] == reader and len(rows) == batch["n_fields"] == len(meta["field_records"]),
                "Reader cache coverage")
        require(all(r["fidx"] == i for i,r in enumerate(rows)), "Reader crop index alignment")
        readers.append(rows)
    cuts = [lock["thresholds"][r]["cutoff"] for r in CUTS]
    lookup = {(r["capture_id"],r["field_role"]):r for r in links if r["reader"] == "pp_v6"}
    result = defaultdict(Counter)
    for cap in meta["capture_meta"]:
        old, new = [cap["g13"][r] for r in CUTS]
        def gate(g):
            return bool(g["gates"]["combined"] and g["all_present"])
        if not gate(new) or new["all_correct"]:
            continue
        hidden = gate(old) and old["all_correct"]
        marginal = cuts[0] <= new["confidence"] < cuts[1]
        for group in (["hidden"] if hidden else [])+(["marginal"] if marginal else []):
            counts = result[group]
            counts["captures"] += 1
            for role in cap["eligible_roles"]:
                if new["fields"][role]["status"] == "correct":
                    continue
                r = lookup[cap["capture_idx"],role]
                counts[r["linkage_status"]] += 1
                if r["linkage_status"] != "UNIQUE_INDEPENDENT_LINK":
                    continue
                counts[r["box_owner"]] += 1
                a, b = [rows[r["crop_id"]] for rows in readers]
                counts["crop_"+"CE"[1-a["correct"]]+"CE"[1-b["correct"]]] += 1
                counts["predictions_agree"] += int(a["pred"] == b["pred"])
                def score(row):
                    return 0.0 if row["null_exact_fp"] else row["h_opt"]
                counts["headroom_decrease"] += int(score(b) < score(a))
                if role == "id_number":
                    x,y = (g["fields"][role]["norm_val"] for g in (old,new))
                    if x and y and old["fields"][role]["status"] == "correct":
                        counts["case_only"] += int(x != y and x.upper() == y.upper())
    return dict(linkage="metadata IDs conditional on cache provenance", groups=dict(result),
                geometric_iou_reverified=False, reader_cache_origin_independently_verified=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private", type=Path)
    print(json.dumps(freeze(parser.parse_args().private), indent=2))
