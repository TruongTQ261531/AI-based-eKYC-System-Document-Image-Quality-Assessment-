"""SE.08-R provenance and aggregate replay. No model invocation or cache changes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

BASE = Path("research/evidence_contract/g13")
OUT = BASE.parent / "local/g13/se08r"
CANDIDATE = BASE / "extension/minimal_artifact/candidate"
LOCK = "740859ce5169a1aca2c90781d5d03971d5349eb9"
ARCHIVE = "b868c96cbf09c9e4373b512c21be1722fe7ccb8c964b2ad8645c5d5b54eb6838"
MODULE = "research.evidence_contract.g13."


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lf(data):
    return data.replace(b"\r\n", b"\n")


def provenance():
    from ... import confirmatory_run as frozen
    from ...confirmatory_acquire import refs_for
    from .se08r_cached_replay import ROLES

    subprocess.run(["git", "merge-base", "--is-ancestor", LOCK, "HEAD"], check=True)
    spec, pin = frozen.committed_lock()
    require(pin == sha(subprocess.check_output(["git", "show", LOCK+":"+(BASE/"confirmatory_lock.json").as_posix()])),
            "Different pre-inference lock")
    require(sha(lf((BASE/"confirmatory_aggregate.json").read_bytes())) == ARCHIVE, "Archive mismatch")
    roster = frozen.validate_roster(spec)
    images, checkpoints = hashlib.sha256(), hashlib.sha256()
    directory = frozen.PRIVATE / "observations"
    require(len(list(directory.glob("*.json"))) == len(roster), "Checkpoint inventory")
    for i, row in enumerate(roster):
        require(frozen.digest(Path(row["image_path"])) == row["sha256"], "Capture bytes changed")
        images.update(bytes.fromhex(row["sha256"]))
        file = directory / f"{i:03d}.json"
        obs = frozen.checkpoint(file, frozen.expected_checkpoint(i, row, pin))
        checkpoints.update(bytes.fromhex(frozen.digest(file)))
        require(bool(obs["geometry"]["view_sha256"]), "Absent paired geometry")
        require(set(refs_for(row["document_type"], row["fields"])) == ROLES[row["document_type"]],
                "External scope differs from eligible roles")
    require(images.hexdigest() == spec["enrollment"]["capture_hash_chain_sha256"], "Image chain mismatch")
    pins = spec["pins"]
    return dict(lock_sha256=pin, locked_sources=len(pins["source_lf_sha256"]),
                assets=len(pins["assets_sha256"]), versions=pins["runtime_versions"],
                mrz_tree_verified=True, roster_verified=True, verified_images=len(roster),
                paired_checkpoints=len(roster), reader_payloads=2*len(roster),
                checkpoint_chain_at_replay=checkpoints.hexdigest(), image_chain=images.hexdigest())


def command(name, args):
    start = perf_counter()
    data = subprocess.check_output(args)
    seconds = perf_counter() - start
    value = json.loads(data)
    (OUT / (name+".json")).write_bytes(lf(data))
    return value, dict(seconds=round(seconds, 4), lf_sha256=sha(lf(data)), exit_code=0)


def verify():
    subprocess.run(["git", "check-ignore", "-q", str(OUT/"test")], check=True)
    OUT.mkdir(exist_ok=True, parents=True)
    start = perf_counter()
    receipt = provenance()
    receipt["preflight_seconds"] = round(perf_counter()-start, 4)
    print("Provenance OK", receipt["paired_checkpoints"], flush=True)
    allow = json.loads((CANDIDATE.parent/"internal_validation_receipt.json").read_bytes())["allowlist"]
    for item in allow:
        payload = lf((CANDIDATE/item["path"]).read_bytes())
        obj = b"blob " + str(len(payload)).encode() + b"\0" + payload
        require(hashlib.sha1(obj).hexdigest() == item["git_blob_sha1"], "Node input mismatch")
    node, receipt["node_cli"] = command("node", ["node", str(CANDIDATE/"verify.cjs")])
    require(node == json.loads((CANDIDATE/"expected_results.json").read_bytes()), "Node result mismatch")
    print("Node CLI matches", flush=True)
    python = [sys.executable, "-B", "-m"]
    analysis, receipt["original"] = command("original", python+[MODULE+"confirmatory_analysis"])
    require(analysis == json.loads((BASE/"confirmatory_aggregate.json").read_bytes()), "JSON mismatch")
    require(receipt["original"]["lf_sha256"] == ARCHIVE, "Normalized bytes mismatch")
    receipt.update(original_lf_match=True, node_expected_match=True, new_inference_calls=0)
    (OUT/"verification.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    verify()
