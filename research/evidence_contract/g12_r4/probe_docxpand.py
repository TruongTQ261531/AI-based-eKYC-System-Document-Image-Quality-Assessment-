"""Bounded metadata-only probe of the first complete DocXPand label entries."""
import collections
import hashlib
import io
import json
import math
import re
import tarfile
import urllib.request

URL = "https://github.com/QuickSign/docxpand/releases/download/v1.0.0/DocXPand-25k.tar.gz.00"
CRITICAL = ("birth_date", "document_number", "expires")
LIMIT = 4 * 1024 * 1024
EXPECTED = "d09c902c99817c7ed34d40a457c38190bc1d656389bbf71306c302e6a7794e89"


def label_entries(text):
    decoder = json.JSONDecoder()
    # Appendix A.3 specifies record objects with an _id followed by annotations.
    pattern = re.compile(r'\{\s*"_id"\s*:\s*"[^"]+"\s*,\s*"annotations"\s*:')
    offset = 0
    while (match := pattern.search(text, offset)) is not None:
        obj, offset = decoder.raw_decode(text, match.start())
        yield obj


def geometry(value):
    if value is None:
        return "missing"
    try:
        axes = [value[f"p{i}"][axis] for i in range(1,5) for axis in ("x","y")]
        if any(type(axis) not in (str,int,float) for axis in axes):
            return "invalid"
        measures = [float(axis) for axis in axes]
        if not all(math.isfinite(m) for m in measures):
            return "invalid"
        points = list(zip(measures[::2],measures[1::2]))
        area = sum(x*y1-y*x1 for (x,y),(x1,y1) in zip(points,points[1:]+points[:1]))
        if abs(area)<=1e-12:
            return "invalid"
        return "inside" if all(0<=c<=1 for p in points for c in p) else "out_of_bounds"
    except (KeyError, TypeError, ValueError):
        return "invalid"


def summarize(rows):
    ids = collections.Counter()
    scenes = []
    templates = []
    fields = collections.defaultdict(collections.Counter)
    occupied = set()
    possible_repeated_values = set()
    scenes_by_doc = collections.defaultdict(set)
    docs_by_scene = collections.defaultdict(set)
    for row in rows:
        doc,sep,side = row["_id"].rpartition("-")
        if not sep or side not in ("front","back"):
            side = "single_or_other"
            doc = row["_id"]
        ids[doc] += 1
        if len(row["annotations"])!=1:
            raise ValueError("Unsupported annotation multiplicity")
        ann, = row["annotations"]
        scenes.append(ann.get("scene_image"))
        if ann.get("scene_image"):
            scenes_by_doc[doc].add(ann["scene_image"])
            docs_by_scene[ann["scene_image"]].add(doc)
        templates.append(ann.get("template"))
        for group, items in ann["fields"].items():
            if not isinstance(items,dict):
                continue
            for key in CRITICAL:
                if key not in items:
                    continue
                f=items[key]
                value=f.get("value")
                has_value=isinstance(value,str) and bool(value.strip()) or isinstance(value,list) and bool(value)
                state=geometry(f.get("position"))
                fields[key]["labeled"] += 1
                fields[key]["value_present"] += int(has_value)
                fields[key][state] += 1
                fields[key]["value_present_geometry_unavailable"] += int(has_value and state!="inside")
                if key=="document_number" and value:
                    k = json.dumps(value,sort_keys=True)
                    if k in occupied:
                        possible_repeated_values.add(k)
                    occupied.add(k)
    return {"records":len(rows),"distinct_side_record_ids":len({r["_id"] for r in rows}),
            "candidate_document_stems":len(ids),"multiple_rows_per_stem":sum(v>1 for v in ids.values()),
            "multiple_scenes_per_stem":sum(len(v)>1 for v in scenes_by_doc.values()),
            "multiple_stems_per_scene":sum(len(v)>1 for v in docs_by_scene.values()),
            "rows_without_scene_id":scenes.count(None),"distinct_scene_ids":len(set(scenes)-{None}),
            "rows_without_template_id":templates.count(None),"distinct_templates":len(set(templates)-{None}),
            "repeated_number_values":len(possible_repeated_values),
            "record_id_suffix_counts":dict(collections.Counter(r["_id"].rpartition("-")[2]
                if r["_id"].rpartition("-")[2] in ("front","back") else "single_or_other" for r in rows)),
            "field_counts":dict(fields)}


def main():
    req=urllib.request.Request(URL,headers={"Range":f"bytes=0-{LIMIT-1}","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=30) as response:
        if response.status!=206 or not response.headers.get("Content-Range","").startswith(
                f"bytes 0-{LIMIT-1}/"):
            raise ValueError("Range contract not honored")
        payload=response.read(LIMIT)
    digest=hashlib.sha256(payload).hexdigest()
    if len(payload)!=LIMIT or digest!=EXPECTED:
        raise ValueError("Reference archive prefix changed")
    with tarfile.open(fileobj=io.BytesIO(payload),mode="r|gz") as archive:
        member=next(m for m in archive if m.isfile() and m.name.endswith("/DocXPand-25k.json"))
        text=archive.extractfile(member).read(LIMIT).decode("utf-8",errors="ignore")
    entries=label_entries(text)
    rows=[next(entries) for _ in range(128)]
    print(json.dumps({"request_bytes":len(payload),"archive_prefix_sha256":digest,
                      "member_uncompressed_bytes":member.size,
                      "all_labels_prefix_opening_kind":text.lstrip()[0],
                      **summarize(rows)},indent=2,sort_keys=True))


if __name__=="__main__":
    main()
