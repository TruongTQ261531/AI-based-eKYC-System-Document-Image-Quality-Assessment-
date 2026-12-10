"""Reconcile frozen OCR observations and generate paired features independently of scoring."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from math import dist
from time import perf_counter

from .eac_mt_core import FAMILIES, TARGETS, paired_role_features
from .eac_mt_graph import RECTIFIED, TD3_LINE2, build_graph, mrz_text
from .field_adapter import extract_fields, extract_td3_mrz, fold, parse_date_candidate
from .mrz_ablation import mrz_line2_checkdigit_gate
from .qualification import HERE, PANELS, ROOT, digest, records, mapped_field
from .qualification_evidence import capture_evidence
from .run_dev_pilot import dev_refs
from .score import category, judge, normalize


ARMS = ("rapid-v5", "pp-v6-medium")
INTERACTIONS = ("same_rival_gap", "shared_alternative_gap", "preference_reversal")


def stable_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()


def capture(raw, quality):
    tokens = raw["tokens"]
    frame = raw.get("geometry", raw.get("mode"))
    evidence = capture_evidence(raw, quality)
    graph = build_graph(tokens, frame)
    isolated = build_graph(tokens, frame, exclude_mrz=True)
    mrz_tokens = [t for t in tokens if TD3_LINE2.fullmatch(mrz_text(t["text"]))]
    checksum = mrz_line2_checkdigit_gate(mrz_tokens, bool(mrz_tokens))
    dates = [date for t in tokens if (date := parse_date_candidate(t["text"]))]
    mrz, _ = extract_td3_mrz(tokens, dates)
    strict, _ = extract_fields(tokens, mode="combined_strict")
    origins = {}
    for role, prediction in evidence["fields"].items():
        if prediction["status"] != "value":
            origins[role] = prediction["status"]
        elif mapped_field(role, mrz.get(role)) == prediction:
            origins[role] = "td3_preemption"
        elif mapped_field(role, strict.get(role)) != prediction:
            origins[role] = "domain_fallback"
        else:
            origins[role] = "visual_assignment"
    return {**evidence, "graph": graph, "isolated": isolated, "checksum": checksum, "origins": origins}


def _literal_positions(cap, role):
    pred = cap["fields"][role]
    if pred["status"] != "value":
        return None
    return [t for t in cap["graph"].tokens if mapped_field(role, t.text) == pred]


@lru_cache(maxsize=8192)
def _position_and_context(token, tokens):
    xmin, ymin = (min(t.rect[i] for t in tokens) for i in (0, 1))
    xmax, ymax = (max(t.rect[i] for t in tokens) for i in (2, 3))
    if xmax <= xmin or ymax <= ymin:
        return None

    def normalized(t):
        x, y, u, v = t.rect
        return ((x + u - 2 * xmin) / (2 * (xmax - xmin)),
                (y + v - 2 * ymin) / (2 * (ymax - ymin)))

    center = normalized(token)
    near = sorted((dist(center, normalized(t)), t.index, fold(t.text)) for t in tokens if t != token)[:4]
    return center, {value for _, _, value in near}


def spatial(a, b, left, right):
    if not left or not right or any(c["graph"].frame not in RECTIFIED for c in (a, b)):
        return None, None
    loc = [[_position_and_context(t, cap["graph"].tokens) for t in matches]
           for cap, matches in ((a, left), (b, right))]
    pairs = [(p, q) for p in loc[0] for q in loc[1] if p is not None and q is not None]
    if not pairs:
        return None, None
    distance = min(dist(p[0], q[0]) for p, q in pairs)
    overlaps = [len(p[1] & q[1]) / len(p[1] | q[1]) for p, q in pairs if p[1] or q[1]]
    return distance, max(overlaps, default=None)


def pool(features, key, a, b):
    available = [x for x in (a, b) if x is not None]
    features[key + "/known"] = len(available)
    features[key + "/min"] = min(available) if available else None
    features[key + "/max"] = max(available) if available else None
    features[key + "/both_min"] = min(available) if len(available) == 2 else None
    features[key + "/delta"] = abs(a - b) if len(available) == 2 else None


def graph_features(features, paired):
    for role, row in paired.items():
        for metric in row["first"]:
            pool(features, f"role/{role}/{metric}", row["first"][metric], row["second"][metric])
        pool(features, f"generic/{role}/cross_support", row["cross_support_first_in_second"],
             row["cross_support_second_in_first"])
        for metric in ("rival_gap", "alternative_gap", "target_support"):
            left, right = row["first"][metric], row["second"][metric]
            features[f"generic/{role}/{metric}/product"] = left * right if None not in (left, right) else None
        for metric in INTERACTIONS:
            features[f"aligned/{role}/{metric}"] = row[metric]


def role_scramble(scores, key):
    replacement = {}
    for family in FAMILIES:
        replacement.update(zip(family, (scores[r] for r in sorted(family, key=lambda r: stable_hash(key + r)))))
    return replacement


def pair_features(a, b, permutation_seed=""):
    features = {}
    for name, values in (
        ("quality_fail", [not c["gates"]["quality"] for c in (a, b)]),
        ("confidence_risk", [1 - c["native_confidence"] for c in (a, b)]),
        ("schema_fail", [not c["gates"]["schema"] for c in (a, b)]),
        ("combined_fail", [not c["gates"]["combined"] for c in (a, b)]),
        ("line2_fail", [None if c["checksum"] is None else not c["checksum"] for c in (a, b)]),
    ):
        pool(features, "standard/" + name, *values)
    for role in TARGETS:
        preds = [cap["fields"][role] for cap in (a, b)]
        for status in ("missing", "abstained", "malformed"):
            features[f"standard/{role}/{status}"] = sum(p["status"] == status for p in preds)
        present = all(p["status"] == "value" for p in preds)
        features[f"standard/{role}/value_disagreement"] = preds[0]["value"] != preds[1]["value"] if present else None
        features[f"standard/{role}/status_disagreement"] = preds[0]["status"] != preds[1]["status"]
        left, right = (_literal_positions(c, role) for c in (a, b))
        pool(features, f"literal/{role}/matches", *(len(x) if x is not None else None for x in (left, right)))
        d, j = spatial(a, b, left, right)
        features[f"literal/{role}/centroid_distance"] = d
        features[f"literal/{role}/neighbor_overlap"] = j
    x, y = (c["graph"].strengths for c in (a, b))
    pair = paired_role_features(x, y, a["fields"], b["fields"])
    graph_features(features, pair)
    isolated = dict(features)
    graph_features(isolated, paired_role_features(a["isolated"].strengths, b["isolated"].strengths,
                                                a["fields"], b["fields"]))
    shuffled = paired_role_features(role_scramble(x, permutation_seed + "/scan"),
                                    role_scramble(y, permutation_seed + "/photo"), a["fields"], b["fields"])
    falsification = dict(features)
    for role, row in shuffled.items():
        for k in INTERACTIONS:
            falsification[f"aligned/{role}/{k}"] = row[k]
    return features, isolated, falsification, pair


def inspect_pair(a, b, specs, features, pair):
    outcomes, tally = {}, Counter()
    for role, spec in specs.items():
        x, y = (judge(c["fields"][role], spec) for c in (a, b))
        for mode, result, cap in (("scan", x, a), ("photo", y, b)):
            outcomes[mode, role] = result[0]
            tally[f"states/{mode}/{result[0]}"] += 1
            tally[f"scored_origin/{result[0]}/{cap['origins'][role]}"] += 1
        tally["pair_taxonomy/" + category(x, y)] += 1
        for key in INTERACTIONS:
            v = pair[role][key]
            if v is not None and v > 0:
                qualifier = "both_correct" if x[0] == y[0] == "correct" else "erroneous"
                tally[f"positive/{key}/{qualifier}"] += 1
                literal_agreement = (pair[role]["agreement"] is True
                                     and (features[f"literal/{role}/matches/both_min"] or 0) > 0)
                if literal_agreement:
                    tally[f"positive_equal_literal_supported/{key}/{qualifier}"] += 1
    bad = [v for v in outcomes.values() if v != "correct"]
    wrong = "wrong_value" in bad
    nonvalue = any(v != "wrong_value" for v in bad)
    harmful = any(c["gates"]["combined"] and any(v != "correct" for (m, _), v in outcomes.items() if mode == m)
                  for mode, c in (("scan", a), ("photo", b)))
    wrong_accepted = any(c["gates"]["combined"] and any(v == "wrong_value" for (m, _), v in outcomes.items() if mode == m)
                         for mode, c in (("scan", a), ("photo", b)))
    visible = any(p["status"] != "value" for c in (a, b) for p in c["fields"].values())
    return {"error": int(bool(bad)), "wrong": int(wrong), "nonvalue": int(nonvalue),
            "harmful": int(harmful), "wrong_accepted": int(wrong_accepted), "visible_nonvalue": int(visible),
            "both_gate_accepted": int(a["gates"]["combined"] and b["gates"]["combined"])}, tally


def audit_capture(c, tally):
    graph = c["graph"]
    tally["captures"] += 1
    tally["edges"] += len(graph.edges)
    tally["ambiguous_headers"] += len(graph.ambiguous_headers)
    tally["mrz_region_detected"] += graph.mrz_region is not None
    tally["mrz_excluded_tokens"] += len(c["isolated"].excluded_mrz_tokens)
    tally["line2_detected"] += c["checksum"] is not None
    tally["line2_pass"] += c["checksum"] is True
    for role, values in graph.strengths.items():
        tally[f"anchor/{role}"] += values is not None
        tally[f"anchored_empty/{role}"] += values == {}
        if values:
            tally[f"unique_candidates/{role}"] += len(values)
    for edge in graph.edges:
        tally[f"edge/{edge.role}/{edge.kind}"] += 1


def from_cache():
    archive = json.loads((HERE / "qualification_modular_aggregate.json").read_bytes())
    results = {arm: [] for arm in ARMS}
    receipt = {}
    for panel, (manifest, incumbent, count, manifest_sha) in PANELS.items():
        entries = records(panel)
        v6 = ROOT / "pp-v6-medium" / panel
        for directory in (incumbent, v6):
            lock = json.loads((directory / "run.json").read_bytes())
            if lock.get("manifest_sha256", lock.get("files", {}).get(manifest.name)) != manifest_sha:
                raise ValueError("Run manifest differs from the frozen panel")
        by_arm = {arm: defaultdict(dict) for arm in ARMS}
        reference_rows = {}
        cache_hashes = {arm: hashlib.sha256() for arm in ARMS}
        elapsed = Counter()
        for i, rec in enumerate(entries):
            if digest(rec["image_path"]) != rec["sha256"]:
                raise ValueError("Source image bytes differ from the paired manifest")
            present = [(incumbent / f"{i:03d}_predicted.json").read_bytes(), (v6 / f"{i:03d}.json").read_bytes()]
            old = json.loads(present[0])
            quality = old.get("base_gates", old.get("gates"))["quality"]
            identity, modality = rec["physical_document_id"], rec["capture_modality"]
            for arm, content in zip(ARMS, present, strict=True):
                raw = json.loads(content)
                if raw["image_sha256"] != rec["sha256"] or modality in by_arm[arm][identity]:
                    raise ValueError("Cached readers do not share a unique verified capture")
                cache_hashes[arm].update(hashlib.sha256(content).digest())
                start = perf_counter()
                by_arm[arm][identity][modality] = capture(raw, quality)
                elapsed[arm] += perf_counter() - start
            # Truth enters the separate scorer, after capture feature generation.
            specs, _ = dev_refs(rec)
            if not all(normalize(s["truth"], s) is not None for s in specs.values()):
                raise ValueError("Invalid archived reference precision")
            reference = (rec["document_type"], specs)
            if reference_rows.setdefault(identity, reference) != reference:
                raise ValueError("Field eligibility or truth differs inside the physical pair")
        receipt[panel] = {}
        for arm in ARMS:
            tally = Counter()
            if len(by_arm[arm]) != count // 2:
                raise ValueError("Expected the full development panel")
            for identity, captures in sorted(by_arm[arm].items()):
                if set(captures) != {"scan", "photo"}:
                    raise ValueError("Incomplete development pair")
                a, b = captures["scan"], captures["photo"]
                for c in (a, b):
                    audit_capture(c, tally)
                    permuted = build_graph(c["tokens"][::-1], c["graph"].frame)
                    if permuted != c["graph"]:
                        raise ValueError("Candidate graph changed under token permutation")
                    tally["token_order_checks"] += 1
                doc_type, specs = reference_rows[identity]
                start = perf_counter()
                f, masked, shuffled, pair = pair_features(a, b, stable_hash("eac-mt-shuffle-v1/" + identity))
                elapsed[arm] += perf_counter() - start
                if (f, masked) != pair_features(b, a)[:2]:
                    raise ValueError("Symmetric model features changed under capture reversal")
                tally["capture_swap_checks"] += 1
                labels, counts = inspect_pair(a, b, specs, f, pair)
                tally.update(counts)
                for name, value in f.items():
                    tally[f"feature_known/{name}"] += value is not None
                    if name.startswith("aligned/"):
                        tally[f"feature_positive/{name}"] += value is not None and value > 0
                results[arm].append(dict(id=identity, panel=panel, kind=doc_type, features=f, isolated=masked,
                                         shuffled=shuffled, **labels))
            replay = archive[panel][arm]
            for mode in ("scan", "photo"):
                for state in ("correct", "missing", "abstained", "malformed", "wrong_value"):
                    if tally[f"states/{mode}/{state}"] != replay["field_output_states"][mode].get(state, 0):
                        raise ValueError("Frozen scorer state counts differ")
            for key, n in replay["taxonomy"].items():
                if tally["pair_taxonomy/" + key] != n:
                    raise ValueError("Frozen pair taxonomy differs")
            receipt[panel][arm] = dict(tally, physical_ids=count // 2, manifest_sha256=manifest_sha,
                                      raw_checkpoint_chain_sha256=cache_hashes[arm].hexdigest(),
                                      graph_and_feature_seconds=elapsed[arm], new_ocr_calls=0)
    return results, receipt


if __name__ == "__main__":
    print(json.dumps(from_cache()[1], indent=2, sort_keys=True, allow_nan=False))
