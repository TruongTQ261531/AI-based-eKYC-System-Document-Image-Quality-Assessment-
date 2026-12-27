"""Check crop re-recognition for S8 using only its four released score columns."""
import argparse
import csv
import gzip
import json
from collections import Counter, defaultdict


def audit(scores, cases):
    with gzip.open(scores, "rt", encoding="utf8") as f:
        paired = defaultdict(dict)
        for row in map(json.loads, f):
            if row["in_m20_shared"] and row["reader"] in ("rapid_v5", "pp_v6"):
                paired[row["field_id"]][row["reader"]] = row
    assert len(paired) == 1492
    signatures = defaultdict(list)
    for rows in paired.values():
        a, b = rows["rapid_v5"], rows["pp_v6"]
        key = tuple(round(row[k], 4) for k in ("h_opt_t4", "native_conf") for row in (a, b))
        signatures[key].append((a["is_correct"], b["is_correct"],
                                a["pred_equiv_group"] == b["pred_equiv_group"],
                                b["h_opt_t4"] < a["h_opt_t4"]))
    with open(cases, newline="") as f:
        cases = [r for r in csv.DictReader(f) if r["case"].startswith("Hidden")]
    keys = [tuple(float(r[k]) for k in ("v5_h", "v6_h", "v5_tok_conf", "v6_tok_conf")) for r in cases]
    assert len(set(keys)) == len(keys) == 6
    assert all(len(signatures[k]) == 1 for k in keys)
    result = [signatures[k][0] for k in keys]
    regression = (1, 0, False, False)
    assert result == [regression]*3 + [(0, 0, True, False), regression, (1, 1, True, False)]
    print("Six unique matches, four crop regressions, one wrong agreement, "
          "one correct agreement, zero headroom decreases.")
    return Counter(result)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--scores", required=True)
    parser.add_argument("--cases", required=True)
    args = parser.parse_args()
    audit(args.scores, args.cases)
