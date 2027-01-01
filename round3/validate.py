"""Round 3 only. Audit supplied results from frozen rows, without the Round 2 runner."""

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REP = HERE / "reproducibility"
sys.path.insert(0, str(REP))
os.environ["RENE_OUT_DIR"] = str(REP)
import round3_rene_validation as original


def read(p):
    return json.loads(p.read_text())


def lines(p):
    return [json.loads(x) for x in p.read_text().splitlines()]


ref = read(REP / "round3_results.json")
pairs = [
    ("v4", "v5"),
    ("v5", "small"),
    ("v5", "medium"),
    ("small", "medium"),
    ("medium", "small"),
]
names = ["v4->v5", "v5->S", "v5->M", "S->M", "M->S"]
methods = ["OldConf", "LowEnt", "JointT4"]


def compare(a, b, path=""):
    if isinstance(b, dict):
        assert a.keys() == b.keys(), path
        return sum(compare(a[k], v, path + "/" + k) for k, v in b.items())
    if isinstance(b, list):
        assert len(a) == len(b), path
        return sum(compare(x, y, path + f"/{i}") for i, (x, y) in enumerate(zip(a, b)))
    if isinstance(b, bool):
        assert a is b, (path, a, b)
        return 1
    if isinstance(b, (int, float)):
        assert not isinstance(a, bool) and abs(a - b) < 1e-6, (path, a, b)
        return 1
    assert a == b, (path, a, b)
    return 0


def manifest(base, pins):
    records = pins.read_text().splitlines()
    for entry in records:
        h, name = entry.split("  ", 1)
        assert hashlib.sha256((base / name).read_bytes()).hexdigest() == h, name
    return len(records)


def full_replay(inputs):
    assert manifest(inputs, HERE / "INPUTS.sha256") == 5
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [sys.executable, "-B", REP / "round3_rene_validation.py"],
            check=True,
            env=dict(os.environ, RENE_DATA_DIR=str(inputs.resolve()), RENE_OUT_DIR=tmp),
        )
        actual = read(Path(tmp) / "round3_results.json")
        n = compare(
            {k: v for k, v in actual.items() if k != "meta"},
            {k: v for k, v in ref.items() if k != "meta"},
        )
        assert n == 2899
        assert (Path(tmp) / "round3_summary_tables.csv").read_bytes() == (
            REP / "round3_summary_tables.csv"
        ).read_bytes()
        pd.testing.assert_frame_equal(
            pd.read_csv(Path(tmp) / "round3_summary_tables.csv"),
            pd.read_csv(REP / "round3_summary_tables.csv"),
            atol=1e-6,
            rtol=0,
        )
        print(
            "PASS",
            "5 original CSV hashes",
            n,
            "numeric or Boolean leaves, plus summary CSV",
        )


def source():
    val, test = read(ROOT / "revision13/scene_groups.json")
    doc = read(ROOT / "reviewer_artifact_v12/results/doc_scores.json")
    rows = read(ROOT / "revision13/test.json")
    data = lines(ROOT / "antigravity_delta/data/width.jsonl")[96:]
    layout = [x["g"] + 1 for x in rows]
    assert len(set(zip(layout, [x["template"] for x in doc]))) == 9
    assert all(
        (g == 4) == (d["template"] == "ID_CARD_TD2_B")
        for g, d in zip(layout, doc, strict=True)
    )
    assert len(set(test) & set(val)) == 433 and len(set(test)) == 1568
    assert len(set(zip(test, [x["scene"] for x in doc]))) == 1568
    df = pd.DataFrame(
        {
            "scene_group": test,
            "field_ordinal": range(1800),
            "layout_group": layout,
            "outside": [x["outside"] for x in doc],
        }
    )
    for i, (x, r, d) in enumerate(zip(data, rows, doc, strict=True)):
        assert i == r["i"] == d["unit"] and x[3][0][:3] == [
            int(p[0]) for p in r["pairs"]
        ]
        for a, b in zip(x[2], r["r"], strict=True):
            assert a[2] == b["ok"] and abs(a[4] - b["conf"]) < 2e-6
    for i, name in enumerate(("v4", "v5", "small", "medium")):
        for col, j in [("correct", 2), ("confidence", 4), ("t4", 5)]:
            df[name + "_" + col + "_w320"] = [x[2][i][j] for x in data]
        for col in ["entropy", "gini"]:
            df[name + "_" + col] = [x["r"][i][col] for x in rows]
    for i, (a, b) in enumerate(pairs[:4]):
        df[a + "_to_" + b + "_disagree_w320"] = [x[3][0][i] for x in data]
    df["seen"] = df.scene_group.isin(val)
    assert df.seen.sum() == 481 and df.outside.sum() == 64
    return pd.read_csv(io.StringIO(df.to_csv(index=False)))


def scores(df, i):
    a, b = pairs[i]
    d = df[df["_to_".join(pairs[min(i, 3)]) + "_disagree_w320"] == 1]

    def v(c):
        return d[c].to_numpy()

    y = v(a + "_correct_w320") * (1 - v(b + "_correct_w320"))
    return (
        d,
        y,
        v(a + "_confidence_w320"),
        -v(a + "_entropy"),
        v(a + "_t4_w320") * (1 - v(b + "_t4_w320")),
    )


def hits(y, s, k):
    cut = np.partition(s, len(s) - k)[len(s) - k]
    above = s > cut
    return float(y[above].sum() + (k - above.sum()) * y[s == cut].mean())


def cycle(df):
    out = []
    for i, pair in enumerate(names):
        _d, y, c, e, j = scores(df, i)
        q = len(y)
        k = round(q / 5)

        def gate(s, q=q, y=y, j=j, k=k):
            ix = np.argsort(-s, kind="stable")[: (q + 1) // 2]
            return hits(y[ix], j[ix], k)

        m = c >= np.sort(c)[-2 * k]
        out.append(
            {
                "pair": pair,
                "Q": q,
                "R": int(y.sum()),
                "k": k,
                "OldConf": hits(y, c, k),
                "LowEnt": hits(y, e, k),
                "JT4": hits(y, j, k),
                "EntG50": gate(e),
                "ConfG50": gate(c),
                "S19c": hits(y[m], j[m], k),
                "RankConfJT4": hits(y, rankdata(c) + rankdata(j), k),
                "RankEntJT4": hits(y, rankdata(e) + rankdata(j), k),
            }
        )
    ext = lines(ROOT / "antigravity_delta/data/extended.jsonl")
    images = {
        "total": len(ext),
        "in_frame": sum(any(t[1] == 0 for t in x[2]) for x in ext),
    }
    compare(
        {"docxpand_05_image_counts": images, "cycle2_candidates": out},
        read(REP / "round3_cycle2_candidates.json"),
    )
    return out


def errors():
    groups = Counter()
    for r in lines(ROOT / "antigravity_factorial/data/p0_factorial_records.jsonl"):
        for c in r["conditions"].values():
            a, b = [c["readers"][m] for m in ("small", "medium")]
            if a["ok"] and not b["ok"]:
                assert a["pred_len"] == r["ref_len"]
                groups[
                    b["error_type"]
                    if a["pred_len"] == b["pred_len"]
                    else "different_length"
                ] += 1
    assert groups == {
        "case_only": 1,
        "substitution_same_length": 25,
        "different_length": 14,
    }
    assert (
        sum(groups.values()) - groups["different_length"]
        == ref["phase1A_factorial_2x2"]["small_to_medium_same_len_sub"]
    )
    return dict(groups)


def lolo(df, i, fixed):
    out = []
    for g in range(1, 10):
        _d, y, c, e, j = scores(df[df.layout_group != g], i)
        k = round(len(y) / 5)
        a, b = hits(y, c, k), hits(y, j, k)
        u, v = hits(y, c, fixed), hits(y, j, fixed)
        out.append(
            {
                "omitted_layout": str(g),
                "Q": len(y),
                "R": int(y.sum()),
                "k20": k,
                "k20_OldConf": a,
                "k20_JointT4": b,
                "k20_LowEnt": hits(y, e, k),
                "k20_C_minus_JT4_pp": 100 * (a - b) / y.sum(),
                "fixed_k": fixed,
                "fk_OldConf": u,
                "fk_JointT4": v,
                "fk_C_minus_JT4_pp": 100 * (u - v) / y.sum(),
            }
        )
    return out


def allocation(df):
    def run(sub, k=None):
        _, y, c, e, j = scores(sub, 2)
        k = k or round(len(y) / 5)
        return dict(zip(methods, [hits(y, x, k) for x in [c, e, j]]))

    detail = []
    for g, sub in df.groupby("layout_group"):
        _, y, *_ = scores(sub, 2)
        z = run(sub)
        detail.append(
            {
                "layout": str(g),
                "Q": len(y),
                "R": int(sum(y)),
                "k_g": round(len(y) / 5),
                "Conf": z["OldConf"],
                "LowEnt": z["LowEnt"],
                "JointT4": z["JointT4"],
            }
        )
    total = {
        a: sum(r[b] for r in detail)
        for a, b in zip(["k"] + methods, ["k_g", "Conf", "LowEnt", "JointT4"])
    }
    return {
        "pooled_k101": run(df, 101),
        "pooled_k99": run(df, 99),
        "per_layout_k99_total": total,
        "per_layout_breakdown": detail,
    }


def diagnostic(df, i, seed):
    # Independent scene resampling. Explicit copies, including zero-change scenes.
    q, y, c, _e, j = scores(df, i)
    scenes = np.unique(df.scene_group)
    ix = np.searchsorted(scenes, q.scene_group)
    rng = np.random.default_rng(seed)
    dist = [[], []]
    for _ in range(10000):
        w = np.bincount(
            rng.integers(len(scenes), size=len(scenes)), minlength=len(scenes)
        )[ix]
        idx = np.repeat(np.arange(len(y)), w)
        reg = y[idx]
        assert reg.sum() and len(idx) >= 50
        for store, k in zip(dist, [50, round(len(idx) / 5)]):
            store.append(
                100 * (hits(reg, c[idx], k) - hits(reg, j[idx], k)) / reg.sum()
            )

    def summarize(v):
        v = np.array(v)
        return {
            "zeros": int(sum(v == 0)),
            "inclusive_tail": min(1, 2 * (1 + min(sum(v >= 0), sum(v <= 0))) / 10001),
            "strict_tail": original.sign_tail_p(v),
            "mean_pp": v.mean(),
            "lo_pp": np.percentile(v, 2.5),
            "hi_pp": np.percentile(v, 97.5),
        }

    return [summarize(v) for v in dist]


def run():
    df = source()
    purged = df[~df.seen]
    assert set(purged.scene_group).isdisjoint(df[df.seen].scene_group)
    inside = df[~df.outside]
    p = {"n_fields": len(purged), "n_scenes": purged.scene_group.nunique()}
    l = {}
    fr = {}
    diag = {}
    for pair, i, fixed in [("S_to_M", 3, 68), ("M_to_S", 4, 68), ("v5_to_M", 2, 101)]:
        a, b = pairs[i]
        p[pair] = original.eval_docxpand_pair(
            purged, a, b, fixed_k=50 if i != 2 else None
        )
        l[pair] = lolo(df, i, fixed)
        fr[pair] = {
            "n_fields": len(inside),
            "pct20": original.eval_docxpand_pair(inside, a, b),
            "fixed_k": original.eval_docxpand_pair(inside, a, b, fixed_k=fixed),
        }
        if i == 2:
            continue
        seed = 20270302 + i
        for tag, k, d in zip(["k50", "pct20"], [50, None], diagnostic(purged, i, seed)):
            key = f"boot_{pair}_{tag}"
            p[key] = original.fast_whole_cluster_bootstrap_doc(
                purged, a, b, seed=seed, fixed_k=k
            )
            target = p[key]["OldConf_minus_JointT4"]
            for stat in ["mean_pp", "lo_pp", "hi_pp", "strict_tail"]:
                compare(
                    d[stat], target["sign_tail_p" if stat == "strict_tail" else stat]
                )
            diag[key] = d
    new = {
        "phase1B_purge_val_scenes": p,
        "phase1B_leave_one_layout_out": l,
        "phase1B_in_frame_only": fr,
        "phase1B_s33c_allocation_reversal": allocation(df),
    }
    for k, z in new.items():
        print(k, compare(z, ref[k]), "matched", flush=True)
    print("errors", errors(), "cycle", len(cycle(df)), flush=True)
    compare(diag, read(HERE / "out/tails.json"))
    print(
        "simulation",
        compare(original.simulation_power_regimes(), ref["phase2_simulation_power"]),
        "matched",
    )
    return diag


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) == 2:
        full_replay(Path(sys.argv[1]))
    else:
        run()
