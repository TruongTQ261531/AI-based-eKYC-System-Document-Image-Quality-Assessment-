import hashlib
import json
from pathlib import Path
SOURCE = Path(__file__).resolve().parents[1]/"data/confirmatory_novelty_aggregate.json"
PANELS = ("M519-PROSP", "M519-TEST", "M20-SHARED", "M20-ALL1644")
POLICIES = {"Raw": "raw_transfer", "Aligned": "uaha", "Guarded": "guarded_uaha"}
SCORES = ("native_conf", "na_codh_t4_bin")


def build_table(aligned=False):
    raw = SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "c23906190661987727caaff89ed7baf12626a8d44201b1dae0de413b51fc0be6"
    data = json.loads(raw)
    rows = []
    for i, name in enumerate(PANELS):
        suite = data[("m519_prosp", "m519", "m20", "m20")[i]]
        transfer = suite["h3_transfer_and_circuit_breaker" + ("_all_1644" if i == 3 else "")]
        guards = {(r["src"], r["tgt"]): r for r in transfer["circuit_breaker"]["pairs"]}
        group = transfer["alpha_0.05"]
        pairs = group["pairs"]
        assert len(guards) == len(pairs) == 10
        assert set(guards) == {(r["src"], r["tgt"]) for r in pairs}
        assert sum(r["true_degrading"] for r in guards.values()) == 4
        for r in pairs:
            g = guards[r["src"], r["tgt"]]
            assert g["cb_conf"]["halted"] == g["cb_t4"]["halted"] == r["cb_halted"]
            assert r["cb_halted"] == g["true_degrading"]
            if i < 3:
                assert g["cb_t2"]["halted"] == g["true_degrading"]
        for label, policy in POLICIES.items():
            cells = [name if label == "Raw" else "", label]
            for score in SCORES:
                values = []
                for r in pairs:
                    m = r["methods"][score]
                    v = m[policy]
                    if label == "Guarded":
                        g = guards[r["src"], r["tgt"]]
                        stop = g["cb_conf" if score == "native_conf" else "cb_t4"]["halted"]
                        if stop:
                            assert v["accepted"] == 0 and v["cov"] == 0
                        else:
                            assert v == m["uaha"]
                    values.append(v)
                empty = sum(v["accepted"] == 0 for v in values)
                coverage = sum(v["cov"] for v in values) / len(values)
                excess = max(max(0, v["risk"] - .05) for v in values if v["accepted"])
                s = group["summary"]["all_pairs"][score + "__" + policy]
                assert empty == s["collapsed_or_halted"]
                assert abs(coverage - s["mean_cov"]) < 1e-12
                assert abs(excess - s["max_violation"]) < 1e-12
                cells.extend([str(empty), f"{100*coverage:.2f}", f"{100*excess:.2f}"])
            if (label == "Aligned") != aligned:
                continue
            if aligned:
                cells=[name,*cells[2:]]
            rows.append(" & ".join(cells) + r" \\")
        if i < 3 and not aligned:
            rows.append(r"\addlinespace")
    if aligned:
        return "\n".join(rows)+"\n"
    return r"""\begin{table*}[t]
\caption{Transfer at 5\% target risk across ten directions per population. Coverage averages all directions. Excess is the largest risk overrun among nonempty selections.}
\label{tab:transfer}
\centering
\small
\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llrrrrrr@{}}
\toprule
 & & \multicolumn{3}{c}{Native confidence} & \multicolumn{3}{c}{Optical headroom (T4)} \\
\cmidrule(lr){3-5}\cmidrule(lr){6-8}
Population & Rule & Empty / 10 & Mean cov. (\%) & Excess (pp) & Empty / 10 & Mean cov. (\%) & Excess (pp) \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular*}
\par\smallskip
\footnotesize Guarded aligns scores and applies the T4 stop. See H5 for alignment alone and H11 for guard decisions.
\end{table*}
"""
