"""Paired cluster inference, guard diagnostics and aggregate-only exports."""
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEED = 20261226
B = 5000
PRIMARY = "joint_T4_minus_old_T4"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def dumps(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"


def export(folder, name, rows, report):
    """Only caller-constructed aggregate records. Exclusive writes avoid overwriting a run."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    keys = list(rows[0])
    require(all(list(r) == keys for r in rows), "mixed table schema")
    payload = dumps(report)
    with (folder / (name + ".csv")).open("x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    def cell(v):
        if v is None:
            return "--"
        if isinstance(v, float):
            require(math.isfinite(v), "nonfinite output")
            return f"{v:.4f}"
        return str(v).replace("_", r"\_")
    with (folder / (name + ".tex")).open("x", encoding="utf-8", newline="\n") as f:
        f.write("% Rows only. Column order: " + ", ".join(keys) + "\n")
        for row in rows:
            f.write(" & ".join(map(cell, row.values())) + r" \\" + "\n")
    with (folder / (name + ".json")).open("x", encoding="utf-8", newline="\n") as f:
        f.write(payload)


def recall(scores, positive, weights):
    """Exact expected recall over random order inside the boundary tie."""
    order = np.argsort(-scores, kind="stable")
    starts = np.r_[0, np.flatnonzero(np.diff(scores[order])) + 1]
    counts = np.add.reduceat(weights[:, order], starts, axis=1)
    hits = np.add.reduceat(weights[:, order] * positive[order], starts, axis=1)
    k = np.maximum(1, np.rint(0.2 * counts.sum(axis=1)))
    room = k[:, None] - (counts.cumsum(axis=1) - counts)
    used = np.clip(room, 0, counts) / np.maximum(counts, 1)
    total = hits.sum(axis=1)
    return np.divide((hits * used).sum(axis=1), total,
                     out=np.full(len(total), np.nan), where=total > 0)


def triage(fields):
    """Resample all templates, including those contributing zero disagreements."""
    queue = [x for x in fields if x["diff"]]
    clusters = sorted({x["cluster"] for x in fields})
    positive = np.array([x["old_ok"] and not x["new_ok"] for x in queue], dtype=int)
    npos = len({x["cluster"] for x, y in zip(queue, positive) if y})
    nneg = len({x["cluster"] for x, y in zip(queue, positive) if not y})
    result = dict(fields=len(fields), templates=len(clusters), disagreements=len(queue),
                  regressions=int(positive.sum()), positive_templates=npos, other_templates=nneg,
                  budget=max(1, round(.2*len(queue))) if queue else 0,
                  inference="insufficient_support")
    if not positive.any():
        return result
    ix = {c: i for i, c in enumerate(clusters)}
    index = np.array([ix[x["cluster"]] for x in queue])
    old, new, conf = np.array([[x["old_h"], x["new_h"], x["old_conf"]] for x in queue]).T
    scores = [old*(1-new), old, conf]
    def estimates(w):
        return np.array([recall(s, positive, w) for s in scores])
    point = estimates(np.ones((1, len(queue)), dtype=int))[:, 0]
    result.update(joint=float(point[0]), incumbent=float(point[1]), confidence=float(point[2]),
                  delta_pp=float(100*(point[0]-point[1])))
    if min(npos, nneg) < 10:
        return result
    rng = np.random.default_rng(SEED)
    diffs = []
    for start in range(0, B, 50):
        sizes = rng.multinomial(len(ix), np.full(len(ix), 1/len(ix)), size=min(50, B-start))
        joint, single, _ = estimates(sizes[:, index])
        diffs.extend(100*(joint-single))
    valid = np.array(diffs)[np.isfinite(diffs)]
    result["valid_draws"] = len(valid)
    if len(valid) >= .99*B:
        result.update(ci95_pp=np.percentile(valid, [2.5, 97.5]).tolist(),
                      se_pp=float(valid.std(ddof=1)), inference="paired_percentile")
    return result


def guard(loss_pp, delta):
    # Round arithmetic noise at strict decision boundaries.
    actual = round(loss_pp, 10) > 5
    stop = round(delta, 12) < -.02
    return ("TP" if actual else "FP") if stop else ("FN" if actual else "TN")


def diagnostics(rows, scenario):
    require(len(rows) > 0, "empty panel")
    def avg(key):
        return math.fsum(x[key] for x in rows)/len(rows)
    loss = 100*(avg("old_ok")-avg("new_ok"))
    result = dict(scenario=scenario, fields=len(rows), loss_pp=round(loss, 8),
                  near=4 <= round(loss, 10) <= 7)
    for key in ("conf", "h"):
        delta = avg("new_"+key)-avg("old_"+key)
        result[key+"_delta"] = round(delta, 10)
        result[key+"_decision"] = guard(loss, delta)
    return result
