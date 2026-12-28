"""Offline author-side experiment. Run with locked follow-up dependencies and private data."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from research.evidence_contract.rene_followup.analysis import digest, require, export, recall
from research.evidence_contract.rene_followup.cohort import audit, fingerprint, read_image, seal, verify
from research.evidence_contract.rene_followup.runtime import engines, pair, predict, reference_crops, summary
from research.evidence_contract.rene_followup.verify import verify_plan
from research.evidence_contract.novelty_expansion.codh_core import norm_text, local_visual_features
import cv2
import numpy as np

PROTOCOL = HERE / "external_validation_protocol.md"


def check_protocol():
    recorded, name = (HERE / "protocol.sha256").read_text().split()
    require(name == PROTOCOL.name and digest(PROTOCOL) == recorded, "protocol changed")
    verify_plan()
    return recorded


def private(name):
    path = Path(name).resolve()
    require(not path.is_relative_to(ROOT), "use a private directory outside Git")
    return path


def check_population(root, frames):
    checks = json.loads((root / "independence.json").read_bytes())
    for key in ("new_mobile_mock_source", "license_reviewed", "ledger_complete",
                "crop_history_complete", "no_reference_reuse", "sampling_audited",
                "near_duplicates_reviewed", "script_compatible", "no_model_selection_exposure"):
        require(checks.get(key) is True, "missing attestation: " + key)
    # Hash all eligible crops, even if several occur in one source frame.
    prior = set((root / "prior_crops.sha256").read_text().splitlines())
    require(prior and all(len(x) == 64 and set(x) <= set("0123456789abcdef") for x in prior),
            "invalid previous crop ledger")
    seen = set()
    for frame in frames:
        crops = reference_crops(read_image(root, frame), frame)
        for crop in crops:
            key = crop_hash(crop)
            require(key not in prior and key not in seen, "duplicate reference crop")
            seen.add(key)
    return len(seen)


def crop_hash(crop):
    return hashlib.sha256(str(crop.shape).encode("ascii") + crop.tobytes()).hexdigest()


def evaluate(root, frames, readers):
    rows = []
    for frame in frames:
        crops = reference_crops(read_image(root, frame), frame)
        old, new = [predict(reader, crops) for reader in readers]
        short = [predict(reader, crops, 2) for reader in readers]
        for i, field in enumerate(frame["fields"]):
            require(all(outputs[i][:2] == reduced[i][:2]
                        for outputs, reduced in zip((old, new), short)), "base output changed")
            record = pair(frame["template"], norm_text(field["text"]), old[i], new[i])
            visual = local_visual_features(crops[i])
            flat = visual["lap_var"] < 2.0 or visual["michelson"] < .05
            record.update(pixel=0. if flat else old[i][1], joint2=short[0][i][2]*(1-short[1][i][2]))
            rows.append(record)
    result = summary(rows)
    q = [r for r in rows if r["diff"]]
    result["strict_drops_all"] = sum(r["new_h"] < r["old_h"] for r in rows)
    result["strict_drops_queue"] = sum(r["new_h"] < r["old_h"] for r in q)
    if result["regressions"]:
        positive = np.array([int(r["old_ok"] and not r["new_ok"]) for r in q])
        for k in ("pixel", "joint2"):
            scores = np.array([r[k] for r in q])
            result["triage"][k] = float(recall(scores, positive, np.ones((1, len(q)), int))[0])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "audit", "lock", "run"])
    parser.add_argument("--input", type=private)
    parser.add_argument("--assets", type=private)
    parser.add_argument("--work", type=private)
    parser.add_argument("--receipt")
    args = parser.parse_args()
    protocol = check_protocol()
    if args.action == "verify":
        print("Verified external protocol and parent analysis plan", protocol)
        return
    root, assets, work = args.input, args.assets, args.work
    require(root is not None, "missing private input")
    cv2.setNumThreads(1)

    def load():
        frames, info = audit(root) if args.action == "audit" else fingerprint(root, assets)
        require(info["scope"] == "new_templates", "only previously unexposed templates")
        require(check_population(root, frames) == info["fields"], "incomplete roster")
        info.update(protocol=protocol, runner=digest(__file__),
                    attestations=digest(root/"independence.json"),
                    prior=digest(root/"prior_crops.sha256"))
        return frames, info

    if args.action != "audit":
        require(assets and work, "missing assets or private work directory")
    frames, info = load()
    if args.action == "audit":
        print(info["templates"], "templates,", info["fields"], "fields audited")
        return
    lock = work/"lock.json"
    if args.action == "lock":
        work.mkdir(parents=True, exist_ok=False)
        print(seal(lock, info))
        return
    verify(lock, args.receipt, info)
    with (work/"STARTED").open("x") as marker:
        marker.write(args.receipt)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        results = evaluate(root, frames, engines(assets, Path(tmp)))
    verify(lock, args.receipt, load()[1])
    export(work, "external_validation_results", [results["triage"]],
           dict(study=results, protocol=protocol, receipt=args.receipt, versions=info["versions"],
                documents=info["documents"], frames=info["frames"]))
    seal(work/"COMPLETE.json", {f.name: digest(f) for f in work.glob("external_validation_results.*")})


if __name__ == "__main__":
    main()
