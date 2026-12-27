"""Check v8 against the preserved v6 results, planning tables and timing export."""
import csv
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
here = Path(__file__).resolve().parent
repo = here.parent
sys.path.insert(0, str(repo / "manuscript/tools"))
import check_v6

check_v6.P = here
assert (here/"generated/tab2_transfer.tex").read_text() == check_v6.build_table().replace("on every evaluated pair.", "on all 40 original comparisons.")
check_v6.check()

csvdir = here/"supplementary/csv"
original = repo/"manuscript_v7"
for old in (original/"supplementary/csv").glob("*.csv"):
    assert (csvdir/old.name).read_bytes() == old.read_bytes()
assert (here/"references.bib").read_bytes() == (repo/"research/evidence_contract/rene_acceptance_strengthening/literature/references.bib").read_bytes()
for item in json.loads((here/"figures/asset_manifest.json").read_bytes())["figures"]:
    assert hashlib.sha256((here/"figures"/item["file"]).read_bytes()).hexdigest() == item["sha256"]

planning = repo/"research/evidence_contract/rene_followup/planning"
for src, dst in [("power","S10_planning"), ("historical","S11_historical")]:
    assert (planning/(src+".csv")).read_bytes() == (csvdir/(dst+".csv")).read_bytes()
sup = (here/"supplementary/supplementary_results.tex").read_text()
plan = json.loads((planning/"power.json").read_bytes())
assert len(plan["sensitivity"]) == 18
for effect in (5, 10, 15):
    values = [f"{r['templates']:,}" for r in plan["sensitivity"] if r["effect_pp"] == effect]
    assert str(effect)+r"\,pp &"+"&".join(values)+r"\\" in sup
scenario = plan["planning_scenario"]
assert (scenario["effect_pp"], scenario["power"], scenario["templates"], scenario["approx_fields"]) == (10, 0.8, 304, 6910)
pilot = plan["pilot"]
assert (pilot["templates"], pilot["positive_templates"], pilot["regressions"], pilot["budget"]) == (33, 10, 12, 65)
assert [round(pilot[k] * pilot["regressions"]) for k in ("joint", "incumbent", "confidence")] == [9, 8, 10]
with (csvdir/"S11_historical.csv").open() as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 80 and sum(r["original"] == "True" for r in rows) == 40
assert len({(r["population"],r["old"],r["new"]) for r in rows}) == 80
assert sum(r["conf_decision"] != r["h_decision"] for r in rows) == 7
near = [r for r in rows if 4 <= float(r["loss_pp"]) <= 7]
assert len(near) == 3 and all(r["original"] == "False" and r["conf_decision"] == r["h_decision"] == "TP" for r in near)
for r in near:
    assert f"{float(r['loss_pp']):.4f}" in sup
    for k in ("conf_delta","h_delta"):
        assert f"{float(r[k]):.5f}" in sup
for label, flag in [("Original 40","True"),("Additional 40","False"),("All 80",None)]:
    for name,key in [("Confidence","conf_decision"),("T4","h_decision")]:
        counts = Counter(r[key] for r in rows if flag is None or r["original"] == flag)
        assert label+" & "+name+" &"+"&".join(str(counts[c]) for c in ("TP","FP","TN","FN"))+r"\\" in sup

with (csvdir/"S12_timing.csv").open() as f:
    timings = list(csv.DictReader(f))
assert len(timings) == 6
# Hash the verified historical timing export with LF line endings.
assert hashlib.sha256((csvdir/"S12_timing.csv").read_bytes()).hexdigest() == (
    "ef05c21b64067a49eca6e74c110a2f6b546f4091d0f552faba2521cf627f627a"
)
for reader, name in [("rapid_v5","PP-OCRv5"),("pp_v6","PP-OCRv6")]:
    modes = {r["mode"]: r for r in timings if r["reader"] == reader}
    assert set(modes) == {"Base","T2","T4"}
    base = float(modes["Base"]["mean_ms"])
    for mode,row in modes.items():
        assert int(row["calls"]) == 300
        mean = float(row["mean_ms"])
        assert math.isclose(mean/base, float(row["ratio_of_means"]))
        assert math.isclose(mean-base, float(row["added_mean_ms"]))
        assert math.isclose(100*(mean/base-1), float(row["overhead_percent"]))
        values = [float(row[k]) for k in ("mean_ms","p50_ms","p95_ms","added_mean_ms","ratio_of_means")]
        assert name+" & "+mode+" & "+" & ".join(f"{x:.2f}" for x in values)+r" \\" in sup
    assert round(100*(1-float(modes["T2"]["mean_ms"])/float(modes["T4"]["mean_ms"]))) == 43
print("Verified S10, S11 and S12, original CSVs, bibliography and figures.")
