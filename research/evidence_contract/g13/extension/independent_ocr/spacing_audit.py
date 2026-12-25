"""Post-result diagnostic only. Never change scoring, choices, or predictions."""
from collections import Counter
from itertools import groupby
import json

from . import runtime as rt


def classify(words, truth):
    # This audit separates whitespace from case folding for the observed
    # relaxed-only matches. All other mismatches remain unexplained.
    hits = set()
    for _, block in groupby(words, lambda w:w["line"]):
        line = [w["text"] for w in block]
        for i in range(len(line)):
            for j in range(i+1,len(line)+1):
                text = " ".join(line[i:j])
                compact = "".join(text.split())
                if not "".join(truth.split()).casefold().startswith(compact.casefold()):
                    break
                if compact == "".join(truth.split()) and text != truth:
                    hits.add("spacing")
                    if i == 0 and j == len(line):
                        hits.add("whole_line_spacing")
                    if j-i>1:
                        hits.add("split_tokens")
                if text.casefold() == truth.casefold() and text != truth:
                    hits.add("case")
    return hits


def run():
    seal = rt.read(rt.LOCAL/"seal.json")
    total = Counter()
    seen = set()
    refs = {p:rt.q.records(p) for p in rt.PANELS}
    for r,d in zip(rt.inputs(),seal["decisions"],strict=True):
        rt.check(r["fp"] == d["fp"], "Unexpected capture")
        if not r["trigger"] or r["kind"] != "rus_internalpassport":
            continue
        rec = refs[r["panel"]][r["index"]]
        spec = rt.q.dev_refs(rec)[0]["id_number"]
        truth = spec["truth"]
        total["cases"] += 1
        total["reference_has_spaces"] += int(any(c.isspace() for c in truth))
        root = rt.LOCAL/"oracle"/r["panel"]
        corrected = rt.read(root / f"{r['index']:03d}_90.json")
        rt.check(corrected["tag"]["angle"] == 90, "Orientation")
        crops = classify(corrected["words"],truth)
        full = set().union(*(classify(v["words"],truth) for v in rt.capture(r,replay=True).values()))
        for stage,flags in (("crop",crops),("full_frame",full)):
            for key in ("spacing","case","whole_line_spacing","split_tokens"):
                total[stage+"_"+key] += int(key in flags)
        total["spacing_match_both"] += int("spacing" in full and "spacing" in crops)
        if "spacing" in crops:
            seen.add(r["identity"])
    total["crop_spacing_ids"] = len(seen)
    rt.check(total["cases"] == 10, "Scope")
    payload = (json.dumps(total,indent=2,sort_keys=True)+"\n").encode()
    dest = rt.HERE/"spacing_aggregate.json"
    if dest.exists():
        rt.check(dest.read_bytes() == payload, "Spacing replay mismatch")
    else:
        with dest.open("xb") as out:
            out.write(payload)
    print(payload.decode())


if __name__ == "__main__":
    run()
