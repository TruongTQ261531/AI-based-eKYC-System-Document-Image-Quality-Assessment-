"""Seal the confirmatory experiment and execute the paired frozen readers."""
import argparse
from collections import Counter
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
from statistics import mean
import subprocess
import sys
from time import perf_counter

import cv2
import numpy as np
import torch
import yaml

from ekyc.config import Settings
from ekyc.module1_quality import QualityAssessment
from research.recovery_assets import CACHE, LATIN_SHA, WHEEL_SHA
from research.recovery_runtime import LCNET_SHA, MODEL_SHA, RecoveryEngine, make_view
from .confirmatory_acquire import PREFLIGHT, PRIVATE, PROTOCOL, SOURCE, encode, seal
from .field_adapter import extract_fields
from .gate_transfer import ARMS
from .gate_transfer_resources import inspect
from .qualification import ASSETS, HERE, ROLES, WEIGHTS, mapped_field, operational_gates
from .run_modular import LOCK, MRZ, READER, digest


LOCK_PATH = HERE / "confirmatory_lock.json"
CONFIG = {"geometry": "shared FastViT completion", "kie": "combined_domain", "reader_order": ARMS,
          "det_limit_type": "max", "det_limit_side_len": 960, "intra_op_num_threads": 2,
          "inter_op_num_threads": 1, "v6_rec_img_shape": [3, 48, 320], "v6_rec_batch_num": 3}
PRIOR = json.loads((HERE / "gate_transfer_feasibility.json").read_bytes())["assets"]


def pinned_paths():
    ckpt = Settings().quality_model
    return {CACHE / "rapidocr-1.4.4.whl": WHEEL_SHA, CACHE / "latin_PP-OCRv5_rec_mobile.onnx": LATIN_SHA,
            CACHE / "lcnet100.onnx": LCNET_SHA, Path("research/cache/docaligner/fastvit_sa24.onnx"): MODEL_SHA,
            ckpt: PRIOR[ckpt.name]["pinned_sha256"], **{ASSETS / k: v for k, v in WEIGHTS.items()}}


def fingerprints():
    assets = {p.name: digest(p) for p in pinned_paths()}
    if assets != {p.name: h for p, h in pinned_paths().items()}:
        raise ValueError("Local model assets differ from the published pins")
    paths = [PROTOCOL, Path("ekyc/config.py"), Path("ekyc/module1_quality.py"), LOCK,
             Path("research/recovery_runtime.py"), Path("research/recovery_assets.py"),
             Path("research/recovery_acquire.py"), Path("research/external_midv2020.py"),
             Path("research/v2_acquire.py"), Path("research/e2e_pipeline.py"),
             *(HERE / n for n in ("acquire_dev_panel.py", "confirmatory_acquire.py", "confirmatory_indexed.py", "confirmatory_run.py",
                                    "confirmatory_analysis.py", "field_adapter.py", "pilot.py", "score.py",
                                    "gate_transfer.py", "qualification.py", "run_dev_pilot.py", "run_modular.py"))]
    deps = {p: version(p) for p in ("numpy", "scipy", "onnxruntime", "torch", "pillow", "pyyaml")}
    deps.update(opencv=cv2.__version__, python=sys.version.split()[0],
                node=subprocess.check_output(["node", "--version"], text=True).strip(),
                mrz=json.loads((MRZ / "package.json").read_bytes())["version"])
    mrz_tree = hashlib.sha256()
    for p in sorted((MRZ / "lib").rglob("*")):
        if p.is_file():
            mrz_tree.update(p.relative_to(MRZ).as_posix().encode())
            mrz_tree.update(bytes.fromhex(digest(p)))
    return {"assets_sha256": assets,
            "source_lf_sha256": {p.name: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in paths},
            "runtime_versions": deps, "mrz_tree_sha256": mrz_tree.hexdigest()}


def lock():
    if LOCK_PATH.exists():
        existing = json.loads(LOCK_PATH.read_bytes())
        validate_roster(existing)
        if existing["pins"] != fingerprints():
            raise ValueError("Existing lock pins a different environment or code snapshot")
        print("Existing pre-inference lock verified", flush=True)
        return
    local = inspect()
    if not all(local["source_entitlement_receipts_match_pins"].values()):
        raise ValueError("Author entitlement receipts differ from frozen pins")
    plan = json.loads((PRIVATE / "plan.json").read_bytes())
    preflight = json.loads(PREFLIGHT.read_bytes())
    if preflight["private_plan_sha256"] != digest(PRIVATE / "plan.json"):
        raise ValueError("Private ranked frame and calibration no longer match the preflight receipt")
    lineage = json.loads((PRIVATE / "lineage.json").read_bytes())
    source = json.loads(SOURCE.read_bytes())
    if source["tar_headers_read"] != 3 or source["status"] != "VERIFIED":
        raise ValueError("Author archive accessibility missing")
    summary = {"resource_check": {"author_receipts_match_prior_pins": local["source_entitlement_receipts_match_pins"],
                                  "free_disk_bytes_at_lock": local["free_disk_bytes_at_check"],
                                  "source_receipt_sha256": hashlib.sha256(encode(source)).hexdigest()},
               "eligible_frame_sha256": plan["frame_sha256"], "private_plan_sha256": digest(PRIVATE / "plan.json"),
               "preflight_sha256": hashlib.sha256(encode(preflight)).hexdigest(),
               "enrollment": {"rank_seed": "ease-gate-confirm-v1", "historical_exposed": plan["historical"],
                              "development_additional": plan["dev30"], "metadata_exclusions": plan["metadata_exclusions"],
                              "eligible_by_type": {k: len(v) for k, v in plan["ranked"].items()}, **lineage},
               "thresholds": plan["thresholds"], "configuration": CONFIG, "pins": fingerprints(),
               "primary": {"margin": 0.02, "bootstrap_draws": 10000, "bootstrap_seed": 20261211}}
    roster = validate_roster(summary)
    replacement_path = PRIVATE / "replacements.json"
    if digest(replacement_path) != lineage["replacement_log_sha256"]:
        raise ValueError("Private reserve replacement log differs from the lineage receipt")
    excluded = {(r["type"], r["archive_name"]) for r in json.loads(replacement_path.read_bytes())}
    selected = [(kind, name) for kind, ranked in plan["ranked"].items()
                for name in [f for f in ranked if (kind, f) not in excluded][:36]]
    observed = [(r["document_type"], Path(r["image_path"]).name) for r in roster if r["capture_modality"] == "scan"]
    if selected != observed or any(digest(Path(r["image_path"])) != r["sha256"] for r in roster):
        raise ValueError("Enrolled capture bytes or reserve order differ from the private plan")
    seal(LOCK_PATH, encode(summary))
    print(f"Locked 360 physical IDs and 720 captures: {digest(LOCK_PATH)}", flush=True)


def validate_roster(spec):
    roster = PRIVATE / "roster.json"
    if digest(roster) != spec["enrollment"]["roster_sha256"]:
        raise ValueError("Private capture roster differs from the lock")
    rows = json.loads(roster.read_bytes())
    count = Counter((r["document_type"], r["physical_document_id"], r["capture_modality"]) for r in rows)
    pairs = Counter((group, pid) for group, pid, mode in count if mode in ("scan", "photo"))
    types = Counter(group for group, pid in pairs)
    if (len(rows) != 720 or len(count) != 720 or len(pairs) != 360 or set(pairs.values()) != {2}
            or dict(types) != spec["enrollment"]["ids_by_type"] or set(types.values()) != {36}):
        raise ValueError("Capture roster is not the locked balanced paired cohort")
    return rows


def committed_lock():
    from_repo = LOCK_PATH.relative_to(Path.cwd()) if LOCK_PATH.is_absolute() else LOCK_PATH
    committed = subprocess.check_output(["git", "show", f"HEAD:{from_repo.as_posix()}"])
    if committed != LOCK_PATH.read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("The local pre-inference lock is different from the committed lock")
    spec = json.loads(committed)
    if encode(spec["pins"]) != encode(fingerprints()):
        raise ValueError("Source, checkpoint or environment diverged from the lock")
    return spec, hashlib.sha256(committed).hexdigest()


def load_readers():
    torch.set_num_threads(2)
    engine = RecoveryEngine()
    from rapidocr_onnxruntime import RapidOCR

    config = yaml.safe_load((ASSETS / "v6_rec.yml").read_bytes())
    keys = PRIVATE / "v6_rec_ctc_keys.txt"
    seal(keys, ("\n".join(config["PostProcess"]["character_dict"]) + "\n").encode())
    engine.readers["v6"] = RapidOCR(
        intra_op_num_threads=CONFIG["intra_op_num_threads"], inter_op_num_threads=CONFIG["inter_op_num_threads"],
        det_limit_type=CONFIG["det_limit_type"], det_limit_side_len=CONFIG["det_limit_side_len"],
        rec_model_path=str((ASSETS / "v6_rec.onnx").resolve()), rec_keys_path=str(keys.resolve()),
        rec_img_shape=CONFIG["v6_rec_img_shape"], rec_batch_num=CONFIG["v6_rec_batch_num"],
    )
    return engine, QualityAssessment(Settings().quality_model)


def capture_observation(engine, quality_engine, img):
    started = perf_counter()
    quality_failure = geometry_failure = None
    try:
        quality = bool(quality_engine.run(img)["passed"])
    except (RuntimeError, ValueError, cv2.error) as exc:
        quality, quality_failure = False, type(exc).__name__
    try:
        view, inverse, mode, _ = make_view(img, engine.locate(img), "completion")
        geometry = {"view_sha256": hashlib.sha256(np.ascontiguousarray(view)).hexdigest(),
                    "shape": list(view.shape), "inverse_transform": inverse.tolist(), "mode": mode}
    except (RuntimeError, ValueError, cv2.error) as exc:
        view = None
        geometry_failure = "geometry/" + type(exc).__name__
        geometry = {"view_sha256": None, "shape": None, "inverse_transform": None, "mode": "failed"}
    records = {}
    for arm, reader in zip(ARMS, (READER, "v6"), strict=True):
        before = perf_counter()
        tokens, values, states, failure = [], {}, {}, geometry_failure
        if view is not None:
            try:
                tokens = engine.ocr(view, reader)["predictions"]
                values, states = extract_fields(tokens, mode=CONFIG["kie"])
            except Exception as exc:
                tokens, failure = [], "reader/" + type(exc).__name__
            if hashlib.sha256(np.ascontiguousarray(view)).hexdigest() != geometry["view_sha256"]:
                raise ValueError("Reader modified the shared rectified input")
        outputs = {k: mapped_field(k, values.get(k), states.get(k, "missing")) for k in ROLES}
        records[arm] = {"tokens": tokens, "predictions": outputs, "failure": failure,
                        "confidence": None if failure else (mean(t["confidence"] for t in tokens) if tokens else 0.0),
                        "gates": operational_gates(outputs, quality), "seconds": perf_counter() - before,
                        "view_sha256": geometry["view_sha256"]}
    return {"geometry": geometry, "quality_failure": quality_failure,
            "readers": records, "seconds": perf_counter() - started}


def checkpoint(path, expected):
    raw = json.loads(path.read_bytes())
    payload = raw["observation"]
    if (raw["provenance"] != expected or raw["payload_sha256"] != hashlib.sha256(encode(payload)).hexdigest()
            or set(payload["readers"]) != set(ARMS)
            or any(r["view_sha256"] != payload["geometry"]["view_sha256"] for r in payload["readers"].values())):
        raise ValueError(f"Checkpoint provenance or payload mismatch: {path.name}")
    return payload


def expected_checkpoint(index, row, lock_hash):
    return {"lock_sha256": lock_hash, "capture_index": index, "image_sha256": row["sha256"]}


def run():
    spec, lock_hash = committed_lock()
    roster = validate_roster(spec)
    runtime = None
    for i, row in enumerate(roster):
        path = Path(row["image_path"])
        if digest(path) != row["sha256"]:
            raise ValueError(f"Input image changed at capture {i}")
        expected = expected_checkpoint(i, row, lock_hash)
        dest = PRIVATE / "observations" / f"{i:03d}.json"
        if dest.exists():
            checkpoint(dest, expected)
        else:
            if runtime is None:
                runtime = load_readers()
            img = cv2.imread(str(path), cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError(f"Decode failed at previously verified capture {i}")
            observation = capture_observation(*runtime, img)
            seal(dest, encode({"observation": observation, "provenance": expected,
                               "payload_sha256": hashlib.sha256(encode(observation)).hexdigest()}))
        if (i + 1) % 20 == 0:
            print(f"Checkpointed {i + 1}/{len(roster)} paired captures", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("lock", "run"))
    args = parser.parse_args()
    if args.step == "lock":
        lock()
    else:
        run()


if __name__ == "__main__":
    main()
