"""WP-C.2 read-only development cache validation. Run at the research root."""
from collections import Counter
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import median
import subprocess

from ... import qualification as q
from ..role_assignment.role_assignment_replay import FULL_TYPES, REV

PANELS = {"dev30": 60, "pilot20": 40}
ARMS = ("rapid-v5", "pp-v6-medium", "partial-42")
# First fingerprinted at WP-C.2 intake. The original Vintern receipt binds
# run settings and aggregate results, but has no raw-output digest chain.
INTAKE = {
    "dev30": "8130b181eabe256672fc4f02cc864222cce76e92c5117c32439ba476a0058c8d",
    "pilot20": "d43c3bc95ac9e315cedf21554ded2c3ede7ea49a4faac4f6e7e71c0a2d70f378",
}
TYPES = FULL_TYPES | {"grc_passport", "rus_internalpassport", "lva_passport"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def source_and_assets():
    base = "research/evidence_contract/g13"
    for pin in (REV, "d1e03f7c4c555f0e2835c7e81ecbf4d4c1e205e8"):
        subprocess.run(["git", "merge-base", "--is-ancestor", pin, "HEAD"], check=True)
    subprocess.run(["git", "diff", "--quiet", REV, "--", base,
                    f":(exclude){base}/extension/**", "research/*.py",
                    "research/results/ocr_labels_v1/models.json",
                    "research/results/vlm_lora_v1/assets.json"], check=True)
    subprocess.run(["git", "diff", "--quiet", "d1e03f7c4c555f0e2835c7e81ecbf4d4c1e205e8",
                    "--", f"{base}/extension/role_assignment/role_assignment_replay.py",
                    f"{base}/extension/WP_C1_INDEPENDENT_FEASIBILITY_20261213.md"], check=True)
    models = read(Path("research/results/ocr_labels_v1/models.json"))
    assets = Path("research/results/vlm_lora_v1/assets.json")
    check(q.digest(assets) == models["base_assets_sha256"] and
          read(assets)["revision"] == "b98f263eab246eb5269ade64edbdca8a887dc44d", "Base receipt")
    adapter = Path(models["adapter_path"])
    check(q.digest(adapter / "adapter_model.safetensors") == models["adapter_sha256"] ==
          "98835d5922f968ce29681e2ec9a2b85f26e87d7ea9538fbfb701cc37cc8a6b27" and
          q.digest(adapter / "adapter_config.json") == models["adapter_config_sha256"], "Adapter")
    for name, pin in q.WEIGHTS.items():
        check(q.digest(q.ASSETS / name) == pin, "PP-OCRv6 assets")


def metadata(line):
    # Both pinned manifests are key-sorted. Skip the complete span containing
    # field categories, fields and ground_truth_reference before JSON decoding.
    start, end = b'"field_category":', b'"image_path":'
    check(line.count(start) == line.count(end) == 1 and line.index(start) < line.index(end),
          "Manifest layout")
    row = json.loads(line[:line.index(start)] + line[line.index(end):])
    return {key: row[key] for key in ("physical_document_id", "document_type",
            "capture_modality", "sha256", "image_path", "split_assignment")}


def timings(rows):
    result = {}
    for key in (*ARMS, "quality"):
        values = [r["times"][key] for r in rows]
        result[key] = {"total": sum(values), "median": median(values)}
    return result


def verify_panel(panel, fingerprints, ids):
    path, old, count, pin = q.PANELS[panel]
    data = path.read_bytes()
    check(sha256(data).hexdigest() == pin, "Manifest fingerprint")
    roster = [metadata(line) for line in data.splitlines()]
    check(len(roster) == count == PANELS[panel], "Panel size")
    module = read(q.HERE / "qualification_modular_aggregate.json")[panel]
    vlm = read(q.HERE / "qualification_vlm_aggregate.json")[panel]["partial-42-projected"]
    historical = read(q.HERE / "eac_mt_method_aggregate.json")["evidence"][panel]
    locks = {**module, "partial-42": vlm}
    for arm in ARMS[1:]:
        config = read(q.ROOT / arm / panel / "run.json")
        is_vlm = arm == "partial-42"
        expected = dict(arm=arm, manifest_sha256=pin, model_sha256={} if is_vlm else q.WEIGHTS,
                        prompt_sha256=sha256(q.PROMPT.encode()).hexdigest() if is_vlm else None,
                        protocol_sha256=q.digest(q.HERE / "QUALIFICATION_PROTOCOL.md"),
                        code_sha256=q.INITIAL_VLM_RUNNER_SHA if is_vlm and panel == "dev30"
                        else q.COMPATIBLE_RUNNER_SHA)
        check(config == locks[arm]["frozen_run"] == expected, "Reader run lock")
    check(vlm["generation_max_new_tokens"] == q.MAX_TOKENS == 128, "Generation limit")
    chains = {a: sha256() for a in ARMS}
    pairs, rows = {}, []
    for i, rec in enumerate(roster):
        identity, kind, mod = (rec[k] for k in ("physical_document_id", "document_type", "capture_modality"))
        check(identity not in ids and rec["split_assignment"] ==
              ("development_pilot" if panel == "pilot20" else "development_independent"), "Panel leakage")
        check(kind in TYPES and mod in ("scan", "photo"), "Unknown stratum")
        pair = pairs.setdefault(identity, {})
        check(mod not in pair, "Duplicate capture")
        pair[mod] = kind
        fp = rec["sha256"]
        check(fp not in fingerprints and q.digest(rec["image_path"]) == fp, "Image fingerprint")
        fingerprints.add(fp)
        paths = [old / f"{i:03d}_predicted.json"] + [
            q.ROOT / a / panel / f"{i:03d}.json" for a in ARMS[1:]]
        raw = []
        for arm, file in zip(ARMS, paths, strict=True):
            blob = file.read_bytes()
            chains[arm].update(sha256(blob).digest())
            raw.append(json.loads(blob))
            check(raw[-1]["image_sha256"] == fp, "Cross-reader fingerprint")
        rapid, pp, vlm_raw = raw
        check(rapid["mode"] == pp["geometry"], "Modular geometry")
        seconds = rapid.get("ocr_geometry_gate_seconds", rapid.get("reader_geometry_gate_seconds"))
        times = dict(zip(ARMS, (seconds, pp["seconds"], vlm_raw["seconds"]), strict=True),
                     quality=rapid["quality_seconds"])
        rows.append(dict(identity=identity, kind=kind, modality=mod, fingerprint=fp, times=times,
                         inputs=(vlm_raw["text"], rapid.get("base_gates", rapid.get("gates"))["quality"],
                                 rapid["tokens"], pp["tokens"])))
    check(len(pairs) * 2 == count and all(p["scan"] == p["photo"] for p in pairs.values()),
          "Incomplete pairing")
    check(Counter(p["scan"] for p in pairs.values()) == {t: count // 20 for t in TYPES}, "Type balance")
    ids.update(pairs)
    costs = timings(rows)
    for arm in ARMS:
        expected = INTAKE[panel] if arm == "partial-42" else historical[arm]["raw_checkpoint_chain_sha256"]
        check(chains[arm].hexdigest() == expected, f"{panel} {arm} checkpoint chain")
        for metric, value in costs[arm].items():
            check(isclose(value, locks[arm]["runtime"]["seconds_" + metric], rel_tol=1e-12),
                  "Archived timing mismatch")
    return rows


def verified_inputs():
    source_and_assets()
    fingerprints, ids = set(), set()
    return {p: verify_panel(p, fingerprints, ids) for p in PANELS}


if __name__ == "__main__":
    print({panel: len(rows) for panel, rows in verified_inputs().items()})
