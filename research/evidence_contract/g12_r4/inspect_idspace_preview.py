"""Inspect only positive annotation metadata in pinned IDSpace browsing previews."""
import collections
import hashlib
import json
import math
from pathlib import Path, PurePosixPath

import duckdb

LOCAL = Path("research/evidence_contract/local/g12_r4/idspace")
PINS = {
    "template":"9d934b3168568d52b7caef43620bdeef74b609651b372b9c203d2d2a0a4e28b4",
    "scan":"be90759506b6920168dc339feba34583ce4f1e922d5e4bf4ff174c5c237a2c46",
}
CRITICAL = ("birthday","card_num1","card_num2","expire_date")
CORNERS = ("top_left","top_right","bottom_left","bottom_right")


def basename(value):
    return PurePosixPath(value.replace("\\","/")).name


def load(connection, kind):
    path = LOCAL/f"{kind}_est.parquet"
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PINS[kind]:
        raise ValueError("Unexpected Parquet preview bytes")
    rows = connection.execute("select filename,annotation from read_parquet(?) where category='positive'",
                              [str(path)]).fetchall()
    records = {basename(filename):json.loads(note) for filename,note in rows}
    if len(records)!=len(rows):
        raise ValueError("Ambiguous filename key")
    return records


def point(value):
    return isinstance(value,list) and len(value)==2 and all(
        type(v) in (int,float) and math.isfinite(v) for v in value)


def main():
    with duckdb.connect() as db:
        template,scan=(load(db,kind) for kind in ("template","scan"))
    template_counts=collections.Counter()
    for label in template.values():
        for k in CRITICAL:
            maybe=label.get(k,{})
            if isinstance(maybe.get("value"),str) and maybe["value"].strip() and isinstance(maybe.get("bbox"),list):
                template_counts[k]+=1
    scan_sources = {basename(row["input_file_path"]) for row in scan.values()}
    stem_match = {PurePosixPath(k).stem for k in template}&{PurePosixPath(k).stem for k in scan_sources}
    print(json.dumps({"data_revision":"a3de23b950d55a39fbd36cfaee16bd260c4d457d",
                      "pins":PINS,"positive_template_rows":len(template),"positive_scan_rows":len(scan),
                      "scan_rows_with_four_finite_corners":sum(all(point(r.get(k)) for k in CORNERS)
                                                               for r in scan.values()),
                      "template_nonempty_value_and_bbox_list":dict(template_counts),
                      "scan_unique_input_basenames":len(scan_sources),
                      "exact_scan_template_basename_joins":len(scan_sources & template.keys()),
                      "exact_scan_template_stem_joins":len(stem_match),"images_decoded":0,"inference":0,
                      "runtime":duckdb.__version__},indent=2,sort_keys=True))


if __name__=="__main__":
    main()
