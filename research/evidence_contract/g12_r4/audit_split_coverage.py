"""Audit template and critical-field retention for candidate DocXPand splits."""
import collections
import hashlib
import io
import json
import tarfile
import urllib.request
from pathlib import PurePosixPath

from audit_docxpand_split import LIMIT, MEMBERS, PREFIX, labels
from probe_docxpand import CRITICAL, URL


def counts(keys, rows):
    selected = [rows[k] for k in keys]
    sides = collections.Counter(f"{r[2]}/{r[1]}" for r in selected)
    three_fields = collections.Counter(f"{r[2]}/{r[1]}" for r in selected if set(CRITICAL)<=r[4].keys())
    by_field = collections.Counter(key for r in selected for key in r[4])
    return {"rows":len(selected),"physical_groups":len({r[0] for r in selected}),
            "scenes":len({r[3] for r in selected}),"template_sides":dict(sorted(sides.items())),
            "in_frame_labeled_fields":{key:by_field[key] for key in CRITICAL},
            "all_three_in_frame_labeled":sum(three_fields.values()),
            "all_three_in_frame_by_template_side":dict(sorted(three_fields.items())),
            "min_nonempty_class_rows":min(sides.values(),default=0)}


def keys_for(input_ids, rows, index):
    return {rows[k][index] for k in input_ids}


def group_components(rows):
    by_key = collections.defaultdict(set)
    for key,entry in rows.items():
        by_key[0,entry[0]].add(key)
        by_key[3,entry[3]].add(key)
    remaining = set(rows)
    while remaining:
        start=remaining.pop()
        cluster={start}
        stack=[start]
        while stack:
            r=rows[stack.pop()]
            new=remaining & (by_key[0,r[0]] | by_key[3,r[3]])
            remaining-=new
            cluster.update(new)
            stack.extend(new)
        yield cluster


def analyze(splits):
    rows = splits["all"]
    train,val,test=({*splits[k]} for k in ("train","val","test"))
    if (len(train),len(val),len(test))!=(18153,3395,3446) or set(rows)!=train | val | test:
        raise ValueError("Archive split differs from the R4 join")
    exposed = keys_for(train|val,rows,0)
    cold = {k for k in test if rows[k][0] not in exposed}
    def purge(partition, protected):
        protected_docs = keys_for(protected,rows,0)
        protected_scenes = keys_for(protected,rows,3)
        return {k for k in partition if rows[k][0] not in protected_docs and
                rows[k][3] not in protected_scenes}
    corrected_train = purge(train,test)
    corrected_val = purge(val,test|corrected_train)
    held = sorted(group_components(rows),key=len,reverse=True)
    if len(held[0])!=20680 or len(cold)!=1214 or len(corrected_train)!=16261 or len(corrected_val)!=1130:
        raise ValueError("Reconciliation with earlier split results failed")
    for a,b in ((test,corrected_train),(test,corrected_val),(corrected_train,corrected_val)):
        if keys_for(a,rows,0)&keys_for(b,rows,0) or keys_for(a,rows,3)&keys_for(b,rows,3):
            raise ValueError("Release purge has a residual document or scene overlap")
    policies={"published_test":test,"held_out_test_subset":cold,
              "fixed_test_purged_train":corrected_train,"fixed_test_purged_val":corrected_val,
              "outside_largest_component":set(rows)-held[0]}
    report={key:counts(ids,rows) for key,ids in policies.items()}
    baseline_classes=set(report["published_test"]["all_three_in_frame_by_template_side"])
    for detail in report.values():
        detail["missing_full_three_test_template_sides"]=sorted(
            baseline_classes-set(detail["all_three_in_frame_by_template_side"]))
    return report


def main():
    request=urllib.request.Request(URL,headers={"Range":f"bytes=0-{LIMIT-1}","Accept-Encoding":"identity"})
    with urllib.request.urlopen(request,timeout=45) as response:
        if response.status!=206 or not response.headers.get("Content-Range","").startswith(f"bytes 0-{LIMIT-1}/"):
            raise ValueError("Archive prefix range was not honored")
        compressed=response.read(LIMIT)
    if len(compressed)!=LIMIT or hashlib.sha256(compressed).hexdigest()!=PREFIX:
        raise ValueError("Archive prefix mismatch")
    splits={}
    with tarfile.open(fileobj=io.BytesIO(compressed),mode="r|gz") as archive:
        for member in archive:
            if not member.isfile():
                continue
            name=PurePosixPath(member.name).name
            if name not in MEMBERS:
                raise ValueError("Expected metadata before all image assets")
            splits[MEMBERS[name]]=labels(archive.extractfile(member))
            if len(splits)==4:
                break
    output={"archive_prefix_sha256":PREFIX,"bytes":LIMIT,"score_access":False,
            "policies":analyze(splits)}
    print(json.dumps(output,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
