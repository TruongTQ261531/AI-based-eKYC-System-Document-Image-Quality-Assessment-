"""Verify eight recovered primary receipts. Does not pronounce the ten-block gate complete."""

import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from audit import HERE, ROOT, read, write

sys.path.insert(0, str(ROOT / "antigravity_delta/g4"))
from events import check
from report import EXPECTED_ORDER, FROZEN, digest, encoded, ref_weights, validate_block


def load_private(work):
    records = work / "records"
    receipts = [read(work / f"primary-{b:02}.json") for b in EXPECTED_ORDER[:8]]
    assert len(list(work.glob("primary-*.json"))) == 8
    obs = [read(records / n) for x in receipts for n in sorted(x["files"])]
    log = work.with_suffix(".log").read_text().splitlines()
    end = log.index(receipts[-1]["end"] + " COMPLETE primary 2")
    return {
        "start": read(work / "start.json"),
        "host": read(records / "host.json"),
        "receipts": receipts,
        "observations": obs,
        "log": "\n".join(log[: end + 1]) + "\n",
    }


def verify(x):
    assert x["host"] == read(ROOT / "antigravity_delta/g4/prior.json")["host"]
    start = x["start"]
    assert (
        start["order"] == EXPECTED_ORDER
        and start["source"] == FROZEN
        and start["same_boot_required"]
    )
    assert len(start["sources"]) == 18
    for p, h in start["sources"].items():
        assert (ROOT / p).resolve().is_relative_to(ROOT) and digest(
            (ROOT / p).read_bytes()
        ) == h
    assert x["log"].startswith((ROOT / "antigravity_delta/g4/events.txt").read_text())
    r = x["receipts"]
    rows = x["observations"]
    assert len(rows) == 56 and [q["block"] for q in r] == EXPECTED_ORDER[:8]
    check(x["log"], r, rows)
    time = datetime.fromisoformat(start["start"])
    for i, entry in enumerate(r):
        b = entry["block"]
        block = rows[i * 7 : i * 7 + 7]
        validate_block(block, b, ref_weights())
        assert entry["mode"] == "primary" and entry["same_boot_checked"]
        assert entry["files"] == {
            f"{b:02}_{j}.json": digest(encoded(y)) for j, y in enumerate(block)
        }
        finish = datetime.fromisoformat(entry["end"])
        assert (finish - time).total_seconds() + 1 >= sum(
            y["wall"] if "wall" in y else sum(k[1] for k in y["fields"]) for y in block
        )
        time = finish
    out = []
    for metric in ["wall", "cpu"]:
        perf = {
            p: np.array([y[metric] for y in rows if y["policy"] == p])
            for p in ["full", "old", "symmetric", "cost"]
        }
        for p, v in perf.items():
            assert len(v) == 8
            lo, q1, m, q3, hi = np.quantile(v, [0, 0.25, 0.5, 0.75, 1])
            a, b, c = np.percentile(100 * (1 - perf["cost"] / v), [25, 50, 75])
            out.append(
                {
                    "schedule": p,
                    "clock": metric,
                    "n": 8,
                    "min": lo,
                    "Q1": q1,
                    "median": m,
                    "Q3": q3,
                    "max": hi,
                    "saving_q1": a,
                    "saving_median": b,
                    "saving_q3": c,
                    "status": "INCOMPLETE",
                }
            )
    write("g4_partial", out)
    print("G4 INCOMPLETE, verified 8/10 same-session primary blocks, 32 x 503 weights")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p = HERE / "g4_partial.json"
    if len(sys.argv) == 2:
        x = load_private(Path(sys.argv[1]))
        verify(x)
        p.write_text(json.dumps(x, separators=(",", ":")) + "\n")
    else:
        verify(read(p))
