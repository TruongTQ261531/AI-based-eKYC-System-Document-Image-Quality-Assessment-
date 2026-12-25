"""G13 offline base Vintern feasibility pilot. See VLM_PROTOCOL.md before execution."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from statistics import median

from research.v2_common import CONFIG, PROMPT
from research.vlm_setup import ROOT, REVISION, sha

HERE = Path(__file__).resolve().parent
PRIVATE = ROOT / "research/evidence_contract/local/g13"
MANIFEST = PRIVATE / "captures.jsonl"


def frozen_configuration():
    names = ["v2_runtime.py", "v2_inputs.py", "v2_common.py", "vlm_runtime.py", "vlm_setup.py"]
    return {
        "checkpoint": "5CD-AI/Vintern-1B-v3_5", "revision": REVISION,
        "adapter": None, "profile": "raw2", "seed": 42, "retries": 0,
        "max_new_tokens": CONFIG["generation_max_new_tokens"], "do_sample": False,
        "prompt_sha256": hashlib.sha256(PROMPT.encode()).hexdigest(),
        "code": {name: sha(ROOT / "research" / name) for name in names},
        "asset_manifest": sha(ROOT / "research/results/vlm_lora_v1/assets.json"),
        "runner_sha256": sha(__file__), "protocol_sha256": sha(HERE / "VLM_PROTOCOL.md"),
        "eligibility_and_common_gate_sha256": sha(HERE / "pilot.py"),
        "scorer_sha256": sha(HERE / "score.py"),
        "roster_sha256": sha(MANIFEST),
    }


def strict_object(text):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("Duplicate key")
            obj[key] = value
        return obj
    try:
        obj = json.loads(text, object_pairs_hook=unique, parse_constant=invalid_constant)
        return obj if isinstance(obj, dict) else None
    except ValueError:
        return None


def invalid_constant(_):
    raise ValueError("Non-JSON constant")


def read_manifest():
    records = [json.loads(line) for line in MANIFEST.read_text(encoding="utf-8-sig").splitlines() if line]
    pairs = defaultdict(dict)
    for r in records:
        if r["split_assignment"] not in ("pilot", "development", "development_pilot"):
            raise ValueError("Non-pilot capture")
        ident, modality = r["physical_document_id"], r["capture_modality"]
        if modality not in ("scan", "photo") or modality in pairs[ident]:
            raise ValueError("Invalid modality or duplicate capture")
        pairs[ident][modality] = r
    if not pairs or any(set(c) != {"scan", "photo"} for c in pairs.values()):
        raise ValueError("Expected complete pilot pairs")
    selected = json.loads((ROOT / "research/data/midv2020/selection.json").read_text(encoding="utf-8"))
    cohort = {"midv2020/" + r["code"] + "/" + Path(r["filename"]).stem for r in selected}
    if len(cohort) != 20 or set(pairs) != cohort:
        raise ValueError("Different pilot roster from the historical selection")
    return pairs


def raw_path(identity, modality):
    tag = hashlib.sha256(identity.encode()).hexdigest()
    return PRIVATE / "vlm_base_raw" / f"{tag}-{modality}.json"


def create_private(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    tmp.rename(path)


def infer(pairs, config):
    from PIL import Image
    from research.v2_runtime import VLM
    import torch
    import psutil

    lock = PRIVATE / "vlm_base_raw/config.json"
    if lock.exists():
        if json.loads(lock.read_text(encoding="utf-8")) != config:
            raise ValueError("Configuration changed since original pilot run")
    else:
        create_private(lock, config)
    model = None
    for idx, (ident, pair) in enumerate(sorted(pairs.items()), 1):
        for modality, r in sorted(pair.items()):
            path = ROOT / r["image_path"]
            image_sha = sha(path)
            if image_sha != r["sha256"]:
                raise ValueError("Pilot capture hash mismatch")
            raw = raw_path(ident, modality)
            if raw.exists():
                if json.loads(raw.read_text(encoding="utf-8"))["image_sha256"] != image_sha:
                    raise ValueError("Checkpoint image changed")
                continue
            if model is None:
                if not (ROOT / "research/results/vlm_lora_v1/training_environment.json").is_file():
                    raise RuntimeError("Frozen runtime environment record missing")
                model = VLM(seed=42, profile="raw2")
            torch.cuda.reset_peak_memory_stats()
            with Image.open(path) as image:
                result = model.fresh(image)
            result.update(image_sha256=image_sha, peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                          process_rss_bytes=psutil.Process().memory_info().rss,
                          cold_load_seconds=model.cold_load_seconds, dtype=str(model.dtype),
                          torch_version=str(torch.__version__), cuda_version=torch.version.cuda,
                          device=torch.cuda.get_device_name(0))
            create_private(raw, result)
        print(f"Completed comparator pairs {idx}/{len(pairs)}", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["infer", "score"])
    args = ap.parse_args()
    pairs = read_manifest()
    config = frozen_configuration()
    if args.action == "infer":
        infer(pairs, config)
        return
    from .pilot import prediction, refs, schema
    from .score import evaluate
    if json.loads((PRIVATE / "vlm_base_raw/config.json").read_text(encoding="utf-8")) != config:
        raise ValueError("Configuration changed since inference")
    rows, seconds, peaks, tokens = [], [], [], []
    for ident, pair in sorted(pairs.items()):
        sample = {"physical_document_id": ident, "split": "pilot", "document_type": pair["scan"]["document_type"],
                  "fields": refs(pair["scan"])}
        if sample["fields"] != refs(pair["photo"]):
            raise ValueError("Different eligible ground truth across paired captures")
        for modality, record in pair.items():
            raw = json.loads(raw_path(ident, modality).read_text(encoding="utf-8"))
            if raw["image_sha256"] != record["sha256"]:
                raise ValueError("Input changed")
            obj = strict_object(raw["text"])
            preds = {}
            for key in sample["fields"]:
                if obj is None or (key in obj and not isinstance(obj[key], str)):
                    preds[key] = {"status":"malformed"}
                elif key not in obj or not obj[key].strip():
                    preds[key] = {"status":"missing"}
                else:
                    preds[key] = prediction(key, obj[key], sample["document_type"])
            accepted = schema(preds, sample["fields"])
            sample[modality] = {"predictions": preds, "gates": {"schema": accepted, "combined": accepted, "mrz": None}}
            seconds.append(raw["wall_seconds"])
            peaks.append(raw["peak_allocated_bytes"])
            tokens.append(raw["generated_tokens"])
        rows.append(sample)
    result = evaluate(rows)
    observations = PRIVATE / "vlm_base_raw/observations.jsonl"
    contents = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    if observations.exists():
        if observations.read_text(encoding="utf-8") != contents:
            raise ValueError("Scored VLM observations changed")
    else:
        with observations.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(contents)
    result.update(config=config, cuda_device=raw["device"], dtype=raw["dtype"], cuda_version=raw["cuda_version"],
                  torch_version=raw["torch_version"], peak_allocated_bytes=max(peaks),
                  generation_token_cap_hits=tokens.count(config["max_new_tokens"]),
                  inference_seconds_sum=sum(seconds), inference_seconds_median=median(seconds))
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
