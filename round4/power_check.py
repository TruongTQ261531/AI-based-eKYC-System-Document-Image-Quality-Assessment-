"""Cross-check the supplied exact paired-event calculation, not a trial."""
from pathlib import Path
import csv
import json
import subprocess
import sys
import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "antigravity_factorial/data"
FILE = HERE / "RENE_Round4_exact_event_power"


def check():
    if not __debug__:
        raise RuntimeError("enable assertions")
    output = subprocess.check_output([sys.executable, "-B", FILE.with_suffix(".py")])
    assert output == FILE.with_suffix(".csv").read_bytes()
    rows = list(csv.DictReader(output.decode().splitlines()))
    assert len(rows)==20
    forward = json.loads((DATA/"p1_paired_hits.json").read_bytes())
    reverse = json.loads((DATA/"p1_reverse_medium_to_small.json").read_bytes())
    m = np.arange(451)
    # ppf returns first c with CDF >= .025. At p=.5 no finite CDF is exactly 1/40.
    k = binom.ppf(.025,m,.5)-1
    worst = 0.
    print("PLANNING ONLY, iid independent regression events, fixed paired selections")
    for label, events, overlap in [
        ("S_to_M", forward["reproduction_receipt"]["regressions"], forward["overlap_uniform_tie"]),
        ("M_to_S", reverse["queue"]["regressions"], reverse["overlap_conf_vs_joint"])]:
        unmatched=overlap["conf_only"]+overlap["joint_only"]
        d=unmatched/events
        mass=binom.pmf(m[None,:],m[:,None],d)
        curves=[]
        for delta in (.1,.2,0):
            q=.5+delta/(2*d)
            curves.append(mass@(binom.cdf(k,m,q)+binom.sf(m-k-1,m,q)))
        minimum=int(np.flatnonzero(curves[0]>=.8)[0])
        assert curves[2].max()<=.05+1e-12
        print(label,"discordance",int(unmatched),"/",events,"first R at 80%",minimum,
              "max null R=1..450",round(float(curves[2].max()),9))
        rr=[r for r in rows if r["observed_pair"]==label]
        assert [int(r["independent_regressions_R"]) for r in rr]==sorted({24,35,77,83,100,200,304,450,minimum-1,minimum})
        for row in rr:
            n=int(row["independent_regressions_R"])
            assert minimum==int(row["min_R_for_80pct_10pp"])
            diff=[abs(float(row["assumed_discordance"])-d)]
            diff.extend(abs(float(row[key])-curve[n]) for key,curve in zip(
                ("power_10pp","power_20pp","null_rejection_rate"),curves,strict=True))
            worst=max(worst,*diff)
            if n in (24,304,450,minimum-1,minimum):
                print(n,row["power_10pp"],row["power_20pp"],row["null_rejection_rate"])
    assert worst<5.01e-10
    print("PASS identical CSV bytes, 20 rows, SciPy binomial cross-check max rounded difference",float(worst))


if __name__ == "__main__":
    check()
