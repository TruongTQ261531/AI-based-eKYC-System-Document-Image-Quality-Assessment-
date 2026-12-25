"""Run fixed G13.11 development baselines, or replay numeric aggregates."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from statistics import mean, median
import sys
from time import perf_counter

from .field_adapter import extract_fields, parse_date_candidate
from .pilot import schema
from .pilot_analysis import analyze, compare, matched_gate_budget
from .run_dev_pilot import DEV_ROOT, MANIFEST as DEV_MANIFEST, dev_refs, digest
from .run_modular import LOCAL, MANIFEST, mrz_gate, write_once
from .score import judge, normalize, rate
from .vlm import strict_object


HERE = Path(__file__).parent
ROOT = LOCAL / "qualification"
ASSETS = ROOT / "assets"
ROLES = ("id_number", "dob", "expiry_date")
PANELS = {
    "pilot20": (MANIFEST, LOCAL / "modular_2079243aed8e", 40, "5d97d06079d9f1dae9d14ebc10b78cf1a98057da4c154c8f8cf59026bb89f349"),
    "dev30": (DEV_MANIFEST, DEV_ROOT / "dev_modular_15a73ae74a63", 60, "25783f2bbe3cc4f254ec43d8f022e3930b3ca648328fa10a86e28b2c3e84aeef"),
}
WEIGHTS = {
    "v6_rec.onnx": "9c09abf0957f7968c7586464b7397b84ad2387a0497a351af40e9acc71b673ba",
    "v6_rec.yml": "991b700facf5b50a7de193468207d5f4255b538dde0d312ae3b7c7a9b6873129",
}
PROMPT = (
    "Đọc giấy tờ này và chỉ trả về một JSON object với ba khóa "
    "id_number, dob, expiry_date. id_number là số giấy tờ, không phải số cá nhân. "
    "Giữ nguyên mọi chữ số, bao gồm số 0 đầu. dob là ngày sinh, "
    "expiry_date là ngày hết hạn, không phải ngày cấp. "
    "Nếu đọc được đầy đủ ngày và năm bốn chữ số, viết YYYY-MM-DD. "
    "Dùng null khi trường không hiện diện, và \"uncertain\" khi có nhưng không đọc chắc chắn. "
    "Chỉ ghi thông tin nhìn thấy. Không đoán."
)
MAX_TOKENS = 128
COMPATIBLE_RUNNER_SHA = "ad3d436c9be68fecb2897a16e57fbffe133314f1d004ec5685e57f3db6acbc9b"
INITIAL_VLM_RUNNER_SHA = "676666a854ba68c151e32b0e46b7cca61d962ff63b1308f6db16b4b8b7099708"


def records(panel):
    manifest, _, count, sha = PANELS[panel]
    if digest(manifest) != sha:
        raise ValueError("Development manifest hash differs from the reviewed snapshot")
    data = [json.loads(line) for line in manifest.read_bytes().splitlines()]
    if len(data) != count or any(r["split_assignment"] not in ("development_pilot", "development_independent") for r in data):
        raise ValueError("Expected only the complete historical development panel")
    return data


def mapped_field(key, value, state="value"):
    if state != "value":
        return {"status": state}
    if not isinstance(value, str) or not value.strip():
        return {"status": "malformed"}
    if key != "id_number":
        value = parse_date_candidate(value)
        if value is None:
            return {"status": "malformed"}
    return {"status": "value", "value": value.strip()}


def vlm_fields(text):
    obj = strict_object(text)
    result = {}
    for role in ROLES:
        if obj is None or set(obj) - set(ROLES):
            result[role] = {"status": "malformed"}
        elif obj.get(role) is None:
            result[role] = {"status": "missing"}
        elif obj[role] == "uncertain":
            result[role] = {"status": "abstained"}
        else:
            result[role] = mapped_field(role, obj[role])
    return result


def operational_gates(fields, quality):
    # Date absence remains an explicit prediction status and can count as a scored error.
    required = {"id_number": {"kind": "identifier"}}
    required.update({r: {"kind": "date"} for r in ROLES[1:]
                     if fields[r]["status"] not in ("missing", "abstained")})
    accepted = schema(fields, required)
    return dict(quality=bool(quality), schema=accepted, combined=accepted and bool(quality))


def modular_reader(weights=WEIGHTS, prefix="v6_rec"):
    import yaml
    from research.recovery_runtime import RecoveryEngine, make_view
    from research.e2e_pipeline import to_source

    for name, sha in weights.items():
        if digest(ASSETS / name) != sha:
            raise ValueError(f"Public asset hash mismatch: {name}")
    package = yaml.safe_load((ASSETS / (prefix + ".yml")).read_text(encoding="utf-8"))
    keys = ASSETS / (prefix + "_ctc_keys.txt")
    write_once(keys, "\n".join(package["PostProcess"]["character_dict"]) + "\n")
    engine = RecoveryEngine()
    from rapidocr_onnxruntime import RapidOCR
    engine.readers["v6"] = RapidOCR(
        intra_op_num_threads=2, inter_op_num_threads=1, det_limit_type="max",
        det_limit_side_len=960, rec_model_path=str((ASSETS / (prefix + ".onnx")).resolve()),
        rec_keys_path=str(keys.resolve()), rec_img_shape=[3, 48, 320], rec_batch_num=3,
    )

    def infer(image):
        start = perf_counter()
        view, inverse, mode, _ = make_view(image, engine.locate(image), "completion")
        tokens = engine.ocr(view, "v6")["predictions"]
        return dict(tokens=tokens, geometry=mode, source_boxes=[t["box"] for t in to_source(tokens, inverse)],
                    seconds=perf_counter() - start)
    return infer


def vlm_reader():
    import torch
    from peft import PeftModel
    from research.v2_runtime import VLM
    from research import labels_study
    from research.v2_inputs import pixels
    import psutil

    manifest = json.loads((labels_study.OUT / "models.json").read_bytes())
    path = Path(manifest["adapter_path"])
    if digest(path / "adapter_model.safetensors") != manifest["adapter_sha256"]:
        raise ValueError("Cached trained adapter hash mismatch")
    torch.set_num_threads(2)

    class FocusedVintern(VLM):
        def prompt_ids(self, patches=None):
            patches = patches or 2
            conv = self.upstream.get_conv_template(self.model.template)
            conv.system_message = self.model.system_message
            conv.append_message(conv.roles[0], "<image>\n" + PROMPT)
            conv.append_message(conv.roles[1], None)
            tag = "<img>" + "<IMG_CONTEXT>" * (self.model.num_image_token * patches) + "</img>"
            prompt = conv.get_prompt().replace("<image>", tag, 1)
            ids = self.tokenizer(prompt, return_tensors="pt", add_special_tokens=True)["input_ids"]
            return ids, self.tokenizer.convert_tokens_to_ids(conv.sep.strip())

    model = FocusedVintern(42, "rect2")
    model.model.language_model = PeftModel.from_pretrained(model.model.language_model, str(path), is_trainable=False)

    def infer(image):
        torch.cuda.reset_peak_memory_stats()
        started = perf_counter()
        view, meta = model.views.prepare(image, model.profile)
        tensor = pixels(view, model.profile).to(device="cuda", dtype=model.dtype)
        with torch.no_grad():
            feature = model.model.extract_feature(tensor)
            output, count = model.infer_features(feature, MAX_TOKENS)
        torch.cuda.synchronize()
        return dict(text=output, generated_tokens=count, seconds=perf_counter() - started,
                    peak_gpu_bytes=torch.cuda.max_memory_allocated(),
                    rss_bytes=psutil.Process().memory_info().rss, geometry=meta["view_mode"])
    return infer


def inference(arm, panel_names):
    import cv2
    from PIL import Image, ImageOps

    runner_sha = digest(__file__)
    infer = None
    for panel in panel_names:
        out = ROOT / arm / panel
        out.mkdir(parents=True, exist_ok=True)
        config = dict(code_sha256=runner_sha, manifest_sha256=PANELS[panel][-1],
                      arm=arm, protocol_sha256=digest(HERE / "QUALIFICATION_PROTOCOL.md"),
                      model_sha256=WEIGHTS if arm == "pp-v6-medium" else {},
                      prompt_sha256=hashlib.sha256(PROMPT.encode()).hexdigest() if arm == "partial-42" else None)
        lock = out / "run.json"
        if lock.exists():
            existing = json.loads(lock.read_bytes())
            allowed = {COMPATIBLE_RUNNER_SHA}
            if arm == "partial-42":
                allowed.add(INITIAL_VLM_RUNNER_SHA)
            if existing["code_sha256"] in allowed:
                config["code_sha256"] = existing["code_sha256"]
        write_once(lock, json.dumps(config, sort_keys=True))
        for i, rec in enumerate(records(panel)):
            dest = out / f"{i:03d}.json"
            path = Path(rec["image_path"])
            if digest(path) != rec["sha256"]:
                raise ValueError("Capture hash mismatch")
            if dest.exists():
                if json.loads(dest.read_bytes())["image_sha256"] != rec["sha256"]:
                    raise ValueError("Checkpoint image mismatch")
                continue
            if infer is None:
                infer = modular_reader() if arm == "pp-v6-medium" else vlm_reader()
            if arm == "pp-v6-medium":
                result = infer(cv2.imread(str(path), cv2.IMREAD_COLOR))
                result["peak_rss_bytes"] = process_peak_rss()
            else:
                with Image.open(path) as source:
                    result = infer(ImageOps.exif_transpose(source).convert("RGB"))
            result["image_sha256"] = rec["sha256"]
            write_once(dest, json.dumps(result, ensure_ascii=False, allow_nan=False))
            if (i + 1) % 5 == 0:
                print(f"{arm} {panel} {i + 1}/{PANELS[panel][2]}", file=sys.stderr, flush=True)


def process_peak_rss():
    import ctypes
    from ctypes import wintypes

    counters = (ctypes.c_size_t * 10)()
    counters[0] = ctypes.sizeof(counters)
    process = ctypes.windll.kernel32.GetCurrentProcess
    process.restype = wintypes.HANDLE
    info = ctypes.windll.psapi.GetProcessMemoryInfo
    info.argtypes = (wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD)
    return int(counters[1]) if info(process(), ctypes.byref(counters), ctypes.sizeof(counters)) else None


def observed_rows(arm, panel, vlm_parser=vlm_fields):
    _, saved, _, _ = PANELS[panel]
    rows, seconds, memories, gpus = {}, [], [], []
    td3, output_counts = set(), Counter()
    role_evidence = Counter()
    for i, rec in enumerate(records(panel)):
        old = json.loads((saved / f"{i:03d}_predicted.json").read_bytes())
        if old["image_sha256"] != rec["sha256"]:
            raise ValueError("Incumbent seen image differs from the frozen input")
        if arm == "rapid-v5":
            raw = old
        else:
            directory = "pp-v6-medium" if arm == "pp-v6-original-kie" else arm
            run = ROOT / directory / panel
            lock = json.loads((run / "run.json").read_bytes())
            if lock["manifest_sha256"] != PANELS[panel][-1]:
                raise ValueError("Reader manifest hash mismatch")
            raw = json.loads((run / f"{i:03d}.json").read_bytes())
        if raw["image_sha256"] != rec["sha256"]:
            raise ValueError("Cross-system input mismatch")
        tokens = raw.get("tokens")
        quality = old.get("base_gates", old.get("gates"))["quality"]
        if tokens is None:
            outputs = vlm_parser(raw["text"])
            confidence = None
            output_counts["invalid_format_captures"] += strict_object(raw["text"]) is None
            output_counts["generation_cap_hits"] += raw["generated_tokens"] == MAX_TOKENS
        else:
            mode = "original" if arm == "pp-v6-original-kie" else "combined_domain"
            values, states = extract_fields(tokens, mode=mode)
            outputs = {k: mapped_field(k, values.get(k), states.get(k, "missing")) for k in ROLES}
            confidence = mean(t["confidence"] for t in tokens) if tokens else 0.0
        gates = operational_gates(outputs, quality)
        identity = rec["physical_document_id"]
        specs, _ = dev_refs(rec)
        if rec["MRZ_applicability"]:
            td3.add(identity)
        # Native verdict comes from OCR alone. Applicability below is retrospective.
        native_mrz = mrz_gate(tokens, True) if tokens is not None and rec["MRZ_applicability"] else None
        observable = {k: outputs[k] for k in specs}
        row = rows.setdefault(identity, dict(physical_document_id=identity, split="development",
                                            document_type=rec["document_type"], fields=specs))
        if row["fields"] != specs:
            raise ValueError("Unequal field references across capture modalities")
        row[rec["capture_modality"]] = dict(predictions=observable, gates={**gates, "td3_retrospective": native_mrz},
                                           confidence=confidence)
        if tokens is not None:
            for k, pred in observable.items():
                if pred["status"] != "value":
                    continue
                role_evidence["value_outputs"] += 1
                exact = any(mapped_field(k, t["text"]) == pred for t in tokens)
                role_evidence["value_outputs_with_exact_standalone_token"] += exact
                if judge(pred, specs[k])[0] == "wrong_value":
                    role_evidence["wrong_values_with_exact_standalone_token"] += exact
        seconds.append(raw.get("seconds", raw.get("ocr_geometry_gate_seconds", raw.get("reader_geometry_gate_seconds"))))
        memories.append(raw.get("peak_rss_bytes", raw.get("rss_bytes", 0)))
        gpus.append(raw.get("peak_gpu_bytes", 0))
    return sorted(rows.values(), key=lambda r: r["physical_document_id"]), td3, dict(
        seconds_total=sum(seconds), seconds_median=median(seconds),
        peak_observed_host_bytes=max(memories) or None, peak_inference_gpu_bytes=max(gpus) or None,
        failures=0, attrition=0, output_format=dict(output_counts), token_evidence=dict(role_evidence))


def rank_risk(rows):
    items = []
    for row in rows:
        for mode in ("scan", "photo"):
            c = row[mode]
            if c["confidence"] is None:
                return None
            items.append((c["confidence"], int(any(judge(c["predictions"][k], s)[0] != "correct"
                                                   for k, s in row["fields"].items()))))
    from .stats_correction import compute_aurc_from_pairs
    return compute_aurc_from_pairs(items)


def additional_metrics(rows):
    failures, errors = Counter(), Counter()
    for row in rows:
        sc, ph = [any(judge(row[m]["predictions"][k], s)[0] != "correct"
                      for k, s in row["fields"].items()) for m in ("scan", "photo")]
        failures["scan"] += sc
        failures["photo"] += ph
        errors["scan_correct_photo_wrong"] += not sc and ph
        errors["scan_wrong_photo_correct"] += sc and not ph
    return dict(all_correct_by_modality={m: rate(len(rows) - n, len(rows)) for m, n in failures.items()},
                document_discordance=dict(errors), ranking=rank_risk(rows))


def aggregate(arms, projections=None):
    report = {}
    for panel in PANELS:
        source, _, _ = observed_rows("rapid-v5", panel)
        configs = {}
        for arm in arms:
            parser = (projections or {}).get(arm)
            rows, subset, runtime = observed_rows("partial-42" if parser else arm, panel, parser or vlm_fields)
            result = analyze(rows, subset)
            result.update(runtime=runtime, **additional_metrics(rows))
            if arm != "rapid-v5":
                result.update(paired_vs_rapid=compare(source, rows),
                              matched_common_gate=matched_gate_budget(source, rows, "combined"))
            configs[arm] = result
        report[panel] = configs
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("infer", "aggregate"))
    parser.add_argument("arms", nargs="+", choices=("rapid-v5", "pp-v6-medium", "pp-v6-original-kie", "partial-42"))
    args = parser.parse_args()
    if args.action == "infer":
        for arm in args.arms:
            if arm in ("pp-v6-medium", "partial-42"):
                inference(arm, ("dev30", "pilot20"))
    else:
        print(json.dumps(aggregate(args.arms), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
