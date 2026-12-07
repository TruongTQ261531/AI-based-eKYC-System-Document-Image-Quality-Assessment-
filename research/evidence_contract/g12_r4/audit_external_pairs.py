"""Recount an independent pipeline's public matched benchmark from Boolean records."""
import collections
import hashlib
import json
import urllib.request

BASE = "https://raw.githubusercontent.com/piyush-gambhir/document-ocr/cd32f9a7f49f4933651ef3faa8143c9a525b3c55/benchmarks/"
PINS = {"before":"fe11683d5e7acfb5b8e93f9e3218d93bf63f5edc476d3dea567eda6151e26697",
        "after":"b291f44987dcf5e8dcb200bb0868870269261d4e9d8be205975b5def64259d61"}


def load_report(name):
    with urllib.request.urlopen(BASE+f"reports/multidoc/{name}.json",timeout=20) as response:
        raw=response.read(1024*1024)
    if hashlib.sha256(raw).hexdigest()!=PINS[name]:
        raise ValueError("Archive hash changed")
    return json.loads(raw)


def cluster_witness(before, after):
    if before["provenance"]["manifestSha256"]!=after["provenance"]["manifestSha256"]:
        raise ValueError("Manifest mismatch")
    def align(report):
        cases = {r["id"]:r for r in report["cases"]}
        if len(cases)!=len(report["cases"]):
            raise ValueError("Duplicated case ID")
        return cases
    a,b=align(before),align(after)
    if a.keys()!=b.keys():
        raise ValueError("Pair keys differ")
    counts=collections.defaultdict(collections.Counter)
    affected=collections.defaultdict(set)
    groups={r["group"] for r in a.values()}
    for key,first in a.items():
        second=b[key]
        if tuple(first[f] for f in ("group","profile","capture","split"))!=tuple(
                second[f] for f in ("group","profile","capture","split")):
            raise ValueError("Pair metadata differs")
        trials=[r["fieldMatches"] for side in (first,second) for r in side["runs"]]
        if len(trials)!=6 or len({frozenset(v) for v in trials})!=1:
            raise ValueError("Repeat or field frame changed")
        metrics=counts[first["split"]]
        metrics["cases"]+=1
        metrics["without_field_truth"]+=int(not trials[0])
        for field in trials[0]:
            flags=[x[field] for x in trials]
            if any(type(v)!=bool for v in flags):
                raise ValueError("Require a Boolean scored field")
            y,z=flags[:3],flags[3:]
            if len(set(y))!=1 or len(set(z))!=1:
                metrics["repeat_unstable_field"]+=1
                continue
            cell = ("pass" if y[0] else "fail")+"_"+("pass" if z[0] else "fail")
            metrics[cell]+=1
            if cell in ("pass_fail","fail_pass"):
                affected[first["split"],cell].add(first["group"])
    return {"case_groups":len(groups),"holdout_status":"author-described tuning suite",
            "manifest_sha256":before["provenance"]["manifestSha256"],
            "same_scorer_hash":before["provenance"]["scorerSha256"]==after["provenance"]["scorerSha256"],
            "same_model_hashes":before["provenance"]["modelSha256"]==after["provenance"]["modelSha256"],
            "cases":len(a),"sha256":PINS,
            "by_split":{k:{**{f:0 for f in ("pass_pass","fail_fail","pass_fail","fail_pass","repeat_unstable_field")},
                            **v,"regressed_groups":len(affected[k,"pass_fail"]),
                            "improved_groups":len(affected[k,"fail_pass"])} for k,v in counts.items()}}


if __name__=="__main__":
    print(json.dumps(cluster_witness(load_report("before"),load_report("after")),indent=2,sort_keys=True))
