"""Optional author-side read-only replay. Requires the original G13 cache and repository."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
import sys

import numpy as np

from reproduce_locked_threshold import require, HERE

G13 = HERE.parents[1] / "g13"
ARMS = ("rapid-v5", "pp-v6-medium")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned():
    content = (G13 / "confirmatory_lock.json").read_bytes().replace(b"\r\n", b"\n")
    require(digest(content) == json.loads((HERE/"locked_inputs.json").read_bytes())["lock_sha256"],
            "Unrecognized source lock")
    spec = json.loads(content)
    for key in ("pilot.py", "score.py"):
        require(digest((G13/key).read_bytes().replace(b"\r\n", b"\n")) ==
                spec["pins"]["source_lf_sha256"][key], "Changed scorer")
    return spec, digest(content)


def calibrate(scores):
    require(scores and all(map(math.isfinite, scores)), "Missing or nonfinite development score")
    choices = [(sum(x >= cut for x in scores), cut) for cut in set(scores)]
    n, value = min(choices, key=lambda nc: (abs(5*nc[0]-4*len(scores)), nc[0]))
    return dict(accepted=n, cutoff=value, available=len(scores), ties_at_cut=scores.count(value))


def development(cache, lock, roster):
    tables = {"pilot20": ("captures.jsonl", "modular_2079243aed8e"),
              "dev30": ("dev_panel/dev_captures.jsonl", "dev_panel/dev_modular_15a73ae74a63")}
    observed = {r["physical_document_id"] for r in roster}
    scores = defaultdict(list)
    for name, (manifest, folder) in tables.items():
        pinned_panel = lock["thresholds"]["calibration"][name]
        records = (cache/manifest).read_bytes()
        require(digest(records) == pinned_panel["manifest_sha256"], "Development bytes changed")
        items = [json.loads(line) for line in records.splitlines()]
        ids = {i["physical_document_id"] for i in items}
        require(len(items) == pinned_panel["captures"] and len(ids)*2 == len(items)
                and not ids & observed, "Panel counts or overlap")
        observed.update(ids)
        for arm in ARMS:
            chain = hashlib.sha256()
            for i, item in enumerate(items):
                src = (cache/folder/f"{i:03d}_predicted.json" if arm == ARMS[0] else
                       cache/"qualification"/arm/name/f"{i:03d}.json")
                raw = src.read_bytes()
                chain.update(hashlib.sha256(raw).digest())
                row = json.loads(raw)
                require(row["image_sha256"] == item["sha256"], "Panel misalignment")
                tokens = row["tokens"]
                scores[arm].append(mean(t["confidence"] for t in tokens) if tokens else 0.0)
            require(chain.hexdigest() == pinned_panel["raw_chains"][arm], "Bad development chain")
    result = {arm:calibrate(v) for arm,v in scores.items()}
    for arm, summary in result.items():
        require(all(summary[k] == lock["thresholds"][arm][k] for k in ("cutoff", "accepted","available")),
                "Calibration disagreement")
    return result


def captures(cache, lock, pin, roster):
    sys.path.insert(0, str(G13.parents[2]))
    from research.evidence_contract.g13.pilot import refs
    from research.evidence_contract.g13.score import judge
    chain = hashlib.sha256()
    policy = {m:Counter() for m in ("none","common","presence","common_presence")}
    check, seen, types, clusters = Counter(), set(), {}, defaultdict(Counter)
    old, new = (lock["thresholds"][a]["cutoff"] for a in ARMS)
    for i,r in enumerate(roster):
        pid, kind, mode = r["physical_document_id"], r["document_type"], r["capture_modality"]
        require((pid,mode) not in seen and mode in ("photo","scan") and types.setdefault(pid,kind)==kind,
                "Invalid pairing")
        seen.add((pid, mode))
        raw = (cache/"confirmatory/observations"/f"{i:03d}.json").read_bytes()
        chain.update(hashlib.sha256(raw).digest())
        row = json.loads(raw)
        require(row["provenance"] == dict(capture_index=i, image_sha256=r["sha256"], lock_sha256=pin),
                "Capture provenance mismatch")
        v = row["observation"]["readers"][ARMS[1]]
        truth = refs(r)
        states = [judge(v["predictions"][k], spec)[0] for k,spec in truth.items()]
        check["eligible_fields"] += len(states)
        check["field_abstentions"] += states.count("abstained")
        check["field_missing"] += states.count("missing")
        correct = all(st == "correct" for st in states)
        score = v["confidence"]
        require(score is None or math.isfinite(score), "Nonfinite score")
        check["missing_score"] += score is None
        check["source_cutoff_ties"] += score == old
        check["target_cutoff_ties"] += score == new
        a, b = (score is not None and score >= cut for cut in (old,new))
        require(not b or a, "Non-nested decisions")
        clusters[kind][pid] += int(a and not b and not correct)
        common = v["gates"]["combined"]
        present = all(st in ("correct","wrong_value") for st in states)
        for mask, active in zip(policy, (True,common,present,common and present)):
            for col, flag in (("transfer",a),("refit",b)):
                policy[mask][col+("_correct" if correct else "_error")] += int(active and flag)
    enrollment = lock["enrollment"]
    require(Counter(types.values()) == enrollment["ids_by_type"] and len(seen) == 2*len(types)
            and check["eligible_fields"] == enrollment["eligible_fields"], "Pair count or field mismatch")
    validation = json.loads((G13/"extension/se_testing/se08r_validation.json").read_bytes())
    require(chain.hexdigest() == validation["checkpoint_chain_at_replay"], "Changed observation chain")
    rng = np.random.default_rng(lock["primary"]["bootstrap_seed"])
    y = np.zeros(lock["primary"]["bootstrap_draws"])
    for kind, ids in sorted(clusters.items()):
        weights = rng.multinomial(len(ids), np.full(len(ids),1/len(ids)), size=len(y))
        y += weights @ [ids[pid] for pid in sorted(ids)]
    return dict(checks=check, policy=policy,
                ordered_bootstrap=np.percentile(y/len(seen),[2.5,97.5]).tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="Local G13 cache directory")
    parser.add_argument("--level", choices=("A","E"), required=True)
    args = parser.parse_args()
    lock, pin = pinned()
    raw = (args.cache/"confirmatory/roster.json").read_bytes()
    require(digest(raw) == lock["enrollment"]["roster_sha256"], "Changed roster")
    roster = json.loads(raw)
    result = (captures(args.cache, lock, pin, roster) if args.level == "A"
              else development(args.cache, lock, roster))
    print(json.dumps(result, indent=2, allow_nan=False))
