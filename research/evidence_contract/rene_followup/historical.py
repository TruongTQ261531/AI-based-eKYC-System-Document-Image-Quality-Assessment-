"""Exploratory P2 check across the ten original and ten reverse/other directions."""
import argparse
import gzip
import itertools
import json
from collections import defaultdict

from .analysis import diagnostics, export, require
from .power import BASE, SCORES, pilot


def screen():
    pilot()  # validates the exact two inputs and historical primary estimates
    panels = defaultdict(lambda: defaultdict(dict))
    with gzip.open(SCORES, "rt", encoding="utf-8") as f:
        for r in map(json.loads, f):
            suite = r["suite"]
            panels[suite][r["field_id"]][r["reader"]] = r
            if r["in_m20_shared"]:
                panels["M20-SHARED"][r["field_id"]][r["reader"]] = r
    original = {(r["source"], r["target"]) for r in json.loads(BASE.read_bytes())["panels"][0]["pairs"]}
    rows = []
    for pop, fields in sorted(panels.items()):
        readers = sorted(next(iter(fields.values())))
        require(len(readers) == 5 and all(sorted(v) == readers for v in fields.values()), "unpaired")
        for src, tgt in itertools.permutations(readers, 2):
            pairs = [dict(old_ok=x[src]["is_correct"], new_ok=x[tgt]["is_correct"],
                          old_h=x[src]["h_opt_t4"], new_h=x[tgt]["h_opt_t4"],
                          old_conf=x[src]["native_conf"], new_conf=x[tgt]["native_conf"])
                     for x in fields.values()]
            rows.append(dict(population=pop, old=src, new=tgt, original=(src, tgt) in original,
                             **diagnostics(pairs, "historical")))
    require(len(rows) == 80 and sum(x["original"] for x in rows) == 40, "direction coverage")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    data = screen()
    near = [r for r in data if r["near"]]
    export(parser.parse_args().out, "historical", data,
           dict(comparisons=len(data), near=near, exploratory=True, independent=False))
    print(near)
