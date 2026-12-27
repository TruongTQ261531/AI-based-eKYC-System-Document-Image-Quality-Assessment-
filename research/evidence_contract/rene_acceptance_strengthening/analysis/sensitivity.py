"""Post-hoc influence and guard screens from the deidentified scores only."""
import argparse
import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def auc(y, score):
    # Mann–Whitney identity with half credit for ties.
    pos, neg = score[y == 1], score[y == 0]
    if not len(pos) or not len(neg):
        raise ValueError("single-class sample")
    diff = pos[:, None]-neg
    return ((diff > 0).sum()+.5*(diff == 0).sum())/diff.size


def store(out, name, rows):
    with (out/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def influence(studio):
    rows = [r["pp_v6"] for r in studio.values()]
    correct = np.array([r["is_correct"] for r in rows])
    shared = np.array([r["in_m20_shared"] for r in rows])
    cluster = np.array([r["cluster_id"] for r in rows])
    c = np.array([r["native_conf"] for r in rows])
    h = np.array([r["h_opt_t4"] for r in rows])
    for name, mask in (("Shared", shared), ("All", np.ones_like(shared)), ("All minus Shared", ~shared)):
        def scores(m):
            return auc(correct[m], c[m]), auc(correct[m], h[m])
        a,b = scores(mask)
        affected = sorted(set(cluster[mask & (correct == 0)]))
        diffs = []
        for group in affected:
            old, new = scores(mask & (cluster != group))
            diffs.append((new-old)*100)
        yield dict(subset=name, crops=int(mask.sum()), errors=int((1-correct[mask]).sum()),
                   error_ids=len(affected), confidence=a, headroom=b, delta_pp=(b-a)*100,
                   leave_one_error_id_out_min=min(diffs), leave_one_error_id_out_max=max(diffs))


def decisions(loss, delta):
    return ("TP" if loss > 5 else "FP") if delta < -.02 else ("FN" if loss > 5 else "TN")


def boundary(panels):
    with (ROOT/"manuscript_v8/supplementary/csv/S11_historical.csv").open() as f:
        history = list(csv.DictReader(f))
    for pop, panel in sorted(panels.items()):
        rows = list(panel.values())
        groups, labels = np.unique([r["pp_v6"]["cluster_id"] for r in rows], return_inverse=True)
        counts = np.bincount(labels)
        m = len(groups)
        boot = np.random.default_rng(20261226).multinomial(m, [1/m]*m, size=5000)
        denom = boot@counts
        for r in history:
            if r["population"] != pop:
                continue
            a,b = r["old"],r["new"]
            def delta(key):
                return np.array([item[b][key]-item[a][key] for item in rows])
            changes = np.array([-100*delta("is_correct"),delta("native_conf"),delta("h_opt_t4")])
            totals = np.stack([np.bincount(labels, weights=v) for v in changes],axis=1)
            lower,upper = np.percentile((boot@totals)/denom[:, None], [2.5,97.5], axis=0)
            result = dict(evidence="RETROSPECTIVE_SENSITIVITY", **r)
            for i,k in enumerate(("loss_pp","conf_delta","h_delta")):
                assert abs(changes[i].mean()-float(r[k])) < 1e-7
                result[k+"_lo"] = round(lower[i],8)
                result[k+"_hi"] = round(upper[i],8)
            for col in ("conf","h"):
                assert decisions(float(r["loss_pp"]),float(r[col+"_delta"])) == r[col+"_decision"]
            result["max_extra_t4_calls"] = 26*len(rows)
            yield result


def summary(results):
    for near in (False, True):
        rows = [r for r in results if not near or r["near"]=="True"]
        for col in ("conf","h"):
            n = Counter(r[col+"_decision"] for r in rows)
            yield dict(evidence="RETROSPECTIVE_SENSITIVITY",scope="4–7 pp" if near else "all",
                       guard=col, **{k:n[k] for k in ("TP","FP","TN","FN")},
                       sensitivity=n["TP"]/(n["TP"]+n["FN"]), stops=n["TP"]+n["FP"],
                       specificity=n["TN"]/(n["TN"]+n["FP"]) if n["TN"]+n["FP"] else "")


def main(out):
    panels = defaultdict(lambda: defaultdict(dict))
    with gzip.open(ROOT/"replication/deidentified_field_scores_v2.jsonl.gz", "rt") as stream:
        for r in map(json.loads,stream):
            panels[r["suite"]][r["field_id"]][r["reader"]] = r
            if r["in_m20_shared"]:
                panels["M20-SHARED"][r["field_id"]][r["reader"]] = r
    out.mkdir(parents=True,exist_ok=True)
    store(out, "studio_influence.csv", list(influence(panels["M20-ALL"])))
    rows = list(boundary(panels))
    assert len(rows)==80 and sum(r["near"]=="True" for r in rows)==3
    store(out, "guard_boundary_results.csv", rows)
    store(out, "guard_confusion_matrix.csv", list(summary(rows)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=HERE)
    main(parser.parse_args().out)
