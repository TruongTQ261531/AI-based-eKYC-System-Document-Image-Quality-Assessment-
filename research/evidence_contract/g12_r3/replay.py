"""Replay the frozen parser over cached, authored V4 predictions."""
import gzip
import hashlib
import json
import time
from collections import Counter
from itertools import product
from pathlib import Path

import cv2
import numpy as np
import scipy

from research.e2e_benchmark import hash_json
from research.layout_kie import extract, to_view
from research.ocr_diagnostic import normalized
from research.recovery_data import seed
from research.recovery_runtime import semantic
from research.recovery_semantic_eval import canonical, score_semantics
from research.recovery_validate import canonical as fingerprint

OUT = Path("research/results/recovery_v4")
CACHE = Path("research/cache/recovery_v4")
LOCAL = Path("research/evidence_contract/local/g12_r3")
READERS = ("rapid_v4", "rapid_latin_v5")
CRITICAL = {"id_number", "student_id", "dob", "expiry_date"}
DIGESTS = {}


def read(path, bind=True):
    path = Path(path)
    contents = path.read_bytes()
    if bind:
        DIGESTS[path.as_posix()] = hashlib.sha256(contents).hexdigest()
    return json.loads(contents)


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def exact(result):
    return {f["field_key"]: f["exact"] for f in result["fields"] if f.get("reference_valid", True)}


def main():
    start = time.perf_counter()
    original = read(OUT/"manifest.json")
    check(original["signature"] == read(CACHE/"signature.json")["signature"], "cache signature")
    recorded_code = read(OUT/"layout_kie.json")
    for path, expected in [("research/layout_kie.py", recorded_code["source_hashes"]["parser"]),
                           ("research/recovery_runtime.py", original["code_sha256"]["recovery_runtime.py"])]:
        raw = Path(path).read_bytes()
        accepted = {hashlib.sha256(raw).hexdigest(), hashlib.sha256(raw.replace(b"\r\n",b"\n")).hexdigest(),
                    hashlib.sha256(raw.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")).hexdigest()}
        check(expected in accepted, "historical source hash differs: "+path)
        DIGESTS[path] = hashlib.sha256(raw).hexdigest()
    anchors = {}
    for name in ("layout_kie_development.json","layout_kie.json"):
        for row in read(OUT/name)["rows"]:
            check(row["uid"] not in anchors or anchors[row["uid"]]==row, "conflicting duplicate layout anchor")
            anchors[row["uid"]] = row
    thresholds = read(OUT/"selector_models.json")["review_thresholds"]
    declared = {r["uid"]:r for r in read(OUT/"dataset_manifest.json") if r["source"]=="authored_specimen"}
    declared.update({r["uid"]:r for r in read(OUT/"layout_stress_acquisition.json")["samples"]})
    stress_rows = read(OUT/"layout_stress.json")
    stress_ocr = {(r["uid"], r["method"]):r for r in stress_rows["rows"] if r["repeat"]==1}
    semantics = {(r["uid"],r["reader"],r["method"]):r for r in read(OUT/"canonical_semantics.json")
                 if r["uid"] in declared and r["method"] in ("raw","completion","bbox")}
    with gzip.open(OUT/"per_image.jsonl.gz","rt",encoding="utf-8") as f:
        native = {(r["uid"],r["engine"],r["policy"]):r for r in map(json.loads,f)
                  if r["repeat"]==1 and r["uid"] in declared and r["policy"] in ("raw","completion","bbox")}
    DIGESTS[(OUT/"per_image.jsonl.gz").as_posix()] = hashlib.sha256((OUT/"per_image.jsonl.gz").read_bytes()).hexdigest()
    samples = [s for s in read("research/data/recovery_v4/samples.json") if s["source"]=="authored_specimen"]
    samples += read("research/data/layout_stress/samples.json")
    check(len(samples)==len(declared)==440 and {s["uid"] for s in samples}==declared.keys(), "sample frame")
    result = []
    counts = Counter()
    for sample in samples:
        uid = sample["uid"]
        entry = declared[uid]
        stress = sample["source"]=="authored_layout_stress"
        for key in ("input_sha256","physical_id","layout","capture"):
            check(entry[key]==sample[key], "source binding mismatch")
        layout = read(CACHE/"layout_kie"/f"case_{seed(uid)}.json")
        anchor = anchors[uid]
        for key in ("signature","input_sha256","uid","ocr_prediction_sha256","baseline","layout_assignment"):
            check(layout[key]==anchor[key], "layout binding mismatch")
        inverse = np.array(layout["_private_inverse"], dtype=float)
        if not stress:
            h = hashlib.sha256(uid.encode()).hexdigest()[:24]
            record = read(CACHE/"pass1"/f"{h}.json")
            check((record["signature"],record["uid"],record["input_sha256"],record["physical_id"]) ==
                  (original["signature"],uid,sample["input_sha256"],sample["physical_id"]), "native binding")
            cache = {(r["engine"],r["policy"]):r for r in record["rows"]}
            for method in ("raw","completion"):
                check(len({(cache[reader,method]["raster_sha256"],cache[reader,method]["transform_mode"],
                            tuple(cache[reader,method]["shape"])) for reader in READERS})==1, "different view raster")
        cells = {}
        coordinate = {}
        expected = {f["key"] for f in sample["fields"]}
        for reader,method in product((READERS[-1],) if stress else READERS, ("raw","completion")):
            if stress:
                native_method = "fixed_completion" if method=="completion" else "raw"
                public = stress_ocr[uid,native_method]
                cached = read(CACHE/"layout_stress"/f"1_{seed(uid)}_{native_method}.json")
                for key in ("uid","signature","prediction_sha256","score","physical_id"):
                    check(cached[key]==public[key], "stress binding mismatch")
                check(cached["selected_policy"]==method, "unexpected stress selected policy")
                ocr = exact(cached["score"])
                wall = cached["actual_wall"]
            else:
                cached = cache[reader,method]
                public = native[uid,reader,method]
                for key in ("raster_sha256","prediction_sha256","transform_mode"):
                    check(cached[key]==public[key], "prediction binding mismatch")
                ocr = exact(public["score"])
                wall = cached["total_wall"]
            if method=="raw" and not stress:
                check(cached["transform_mode"]=="raw", "raw frame not identity")
            pred = cached["_private_predictions"]
            expected_digest = fingerprint(pred) if stress else hash_json([
                {"text":normalized(p["text"]),"box":np.round(p["box"],5).tolist()} for p in pred])
            check(expected_digest==cached["prediction_sha256"], "text/box hash mismatch")
            viewed = pred if method=="raw" else to_view(pred,inverse)
            if method=="completion" and reader==READERS[-1]:
                check(fingerprint(pred)==anchor["ocr_prediction_sha256"] and
                      fingerprint(viewed)==fingerprint(layout["_private_framed_predictions"]),
                      "completion frame does not reproduce")
            base = cached["_private_semantic"] if "_private_semantic" in cached else semantic(viewed)
            clock = time.perf_counter()
            spatial,_,_ = extract(viewed)
            parser_sec = time.perf_counter()-clock
            other_frame = pred if method=="completion" else to_view(pred,inverse)
            check([(p["text"],p["confidence"]) for p in other_frame] ==
                  [(p["text"],p["confidence"]) for p in viewed], "coordinate swap touched recognition")
            other_fields,_,_ = extract(other_frame)
            controls = {}
            if stress:
                for label,mult,shift in (("translate",1,128),("scale2",2,0)):
                    transformed = [dict(p,box=(np.asarray(p["box"],dtype=float)*mult+shift).tolist())
                                   for p in viewed]
                    controls[label] = exact(score_semantics(sample,extract(transformed)[0]))
            coordinate[f"{reader}/{method}"] = {"opposite":exact(score_semantics(sample,other_fields)),
                "controls":controls,
                "changed_critical":any(canonical(k,other_fields.get(k))!=canonical(k,spatial.get(k))
                                       for k in expected & CRITICAL)}
            if method=="completion" and reader==READERS[-1]:
                check(spatial==layout["_private_graph_fields"] and base==layout["_private_base_fields"],
                      "completion output changed")
                counts["completion_value_parity"] += 1
            base_values = {key:canonical(key,base.get(key)) for key in expected}
            spatial_values = {key:canonical(key,spatial.get(key)) for key in expected}
            disagreement = {key for key in expected if base_values[key]!=spatial_values[key]}
            for parser,values,fields in (("baseline",base_values,base),("spatial",spatial_values,spatial)):
                scored = exact(score_semantics(sample,fields))
                check(scored.keys() == ocr.keys(), "OCR and semantic targets differ")
                if not stress and parser=="baseline":
                    check(scored==exact(semantics[uid,reader,method]), "native semantic outcome mismatch")
                    counts["native_baseline_field_parity"] += len(scored)
                if method=="completion" and reader==READERS[-1]:
                    check(scored==exact(anchor["baseline" if parser=="baseline" else "layout_assignment"]),
                          "historical layout scores differ")
                confidence = float(np.mean([p["confidence"] for p in pred])) if pred else 0.0
                confidence_review = not pred or confidence < thresholds[reader]["fixed_completion"]
                if stress and method=="completion":
                    check(confidence_review==cached["review_recommended"], "review replay mismatch")
                missing = {key for key in expected if values[key] is None}
                cells["/".join((reader,method,parser))] = {
                    "ocr":ocr, "kie":scored, "present":sorted(expected-missing),
                    # Hash only inside the ignored cache, keeping equality on canonical values.
                    "values":{k:hash_json(v) for k,v in values.items()}, "confidence":confidence,
                    "disagreement":sorted(disagreement), "confidence_review":confidence_review,
                    "critical_review":bool(missing & CRITICAL), "schema_review":bool(missing),
                    "wall":wall, "extra_parser_wall":parser_sec if parser=="spatial" else 0.0,
                    "ocr_text_fingerprint":hash_json(sorted(normalized(p["text"]) for p in pred)),
                }
        # Original bbox transcript/KIE baseline is available without reconstructing its spatial frame.
        bbox = {} if stress else {reader:{"ocr":exact(native[uid,reader,"bbox"]["score"]),
                    "kie":exact(semantics[uid,reader,"bbox"])} for reader in READERS}
        result.append({"uid":uid,"id":sample["physical_id"],"role":sample["role"],"source":sample["source"],
                       "layout":sample["layout"],"capture":sample["capture"],"schema":sorted(expected),
                       "cells":cells,"bbox":bbox,"coordinate":coordinate})
    counts.update(images=len(result), ids=len({r["id"] for r in result}),
                  condition_images=sum(len(r["cells"]) for r in result), new_model_calls=0)
    LOCAL.mkdir(parents=True,exist_ok=True)
    payload = {"rows":result,"counts":dict(counts),"input_hashes":DIGESTS,
               "runtime":{"python":__import__("platform").python_version(),"opencv":cv2.__version__,
                          "numpy":np.__version__,"scipy":scipy.__version__},"time_sec":time.perf_counter()-start}
    out = LOCAL/"replay.json"
    partial = out.with_suffix(".partial")
    partial.write_text(json.dumps(payload,ensure_ascii=False),encoding="utf-8")
    partial.replace(out)
    print(json.dumps(dict(counts)))


if __name__=="__main__":
    main()
