"""Rebuild or verify the v6 transfer table and check manuscript cross-references."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re

P = Path(__file__).resolve().parents[1]
R = P.parent
SOURCE = R / "research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json"
PANELS = ("M519-PROSP", "M519-TEST", "M20-SHARED", "M20-ALL1644")
POLICIES = {"Raw": "raw_transfer", "Aligned": "uaha", "Guarded": "guarded_uaha"}
SCORES = ("native_conf", "na_codh_t4_bin")


def build_table():
    raw = SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a"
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
            rows.append(" & ".join(cells) + r" \\")
        if i < 3:
            rows.append(r"\addlinespace")
    return r"""\begin{table*}[t]
\caption{Cutoff transfer at 5\% target risk across ten directions per population. Empty counts pairs accepting no fields. Coverage averages all ten pairs. Max excess is the largest risk above target among nonempty pairs.}
\label{tab:transfer}
\centering
\small
\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llrrrrrr@{}}
\toprule
 & & \multicolumn{3}{c}{Native confidence} & \multicolumn{3}{c}{Optical headroom (T4)} \\
\cmidrule(lr){3-5}\cmidrule(lr){6-8}
Population & Rule & Empty & Coverage (\%) & Max excess (pp) & Empty & Coverage (\%) & Max excess (pp) \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular*}
\par\smallskip
\footnotesize Aligned uses UAHA. Guarded adds the T4 stop decision, which agreed with the confidence-only decision on every evaluated pair.
\end{table*}
"""


def check():
    tex = (P / "main.tex").read_text(encoding="utf-8")
    keys = re.findall(r"^@\w+\{([^,]+),", (P / "references.bib").read_text(encoding="utf-8"), re.M)
    cites = set(",".join(re.findall(r"\\cite\{([^}]+)\}", tex)).split(","))
    assert len(keys) == len(set(keys)) and cites == set(keys)
    assert "https://figshare.com/s/b390ba15b1eb5ce78a17" in tex
    with (P / "supplementary/csv/S7a_bootci_23_supported_10_20_30.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["contrast"] == "A3" and r["budget_pct"] == "20"]
    same = [r for r in rows if {r["src"], r["tgt"]} <= {"rapid_v4", "rapid_v5", "pp_v6"}]
    assert len(rows) == 23 and len(same) == 4
    mobile = [r for r in rows if r["suite"].startswith("M519")]
    assert len(mobile) == 13 and all(float(r["ci95_lo_pp"]) <= 0 for r in mobile)
    assert sorted(round(float(r["est_pp"]), 1) for r in same) == [8.3, 10.5, 28.6, 95.0]
    raw = (R / "research/evidence_contract/g13/extension/se_testing/se08r_aggregate.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "34cb7564a8ca1f20b2210e27e6039522688b520af5cd51e575a51a73397e6d29"
    policies = json.loads(raw)["policies"]
    supplement = (P / "supplementary/supplementary_results.tex").read_text(encoding="utf-8")
    with (P / "supplementary/csv/S1c_validation_replay.csv").open() as f:
        replay = list(csv.DictReader(f))
    assert [r["validation"] for r in replay] == ["none", "common", "presence", "common_presence"]
    for row in replay:
        pair = policies[row["validation"]]["same_target_cutoff_transfer_vs_requalified"]
        before, after = [pair[k]["accepted_risk"] for k in ("before", "after")]
        a, b, c, d = before["d"], before["n"], after["d"], after["n"]
        assert f"& {b}/{a} & {d}/{c} & {b-d}, {a-b-c+d}" in tex
        # Stored differences use refit minus transfer. Reverse both sign and interval endpoints.
        ci = pair["paired_differences"]["harmful_prevalence"]["descriptive_95"]
        lo, hi = [round(-100*x, 2) or 0.0 for x in reversed(ci)]
        pp = round(100*(b-d)/720, 2)
        assert list(map(float, list(row.values())[1:])) == [a-b, b, c-d, d, b-d, a-b-c+d, pp, lo, hi]
        assert (f"& {a-b} / {b} & {c-d} / {d} & {b-d} & {a-b-c+d} & "
                f"{pp:.2f} [{lo:.2f}, {hi:.2f}]") in supplement
    full = policies["common_presence"]
    for key, changes, new, hidden in [("gate_only", 47, 9, 6), ("reader_swap_reader_specific_cutoff", 102, 8, 5)]:
        moves = full[key]["movements"]
        assert (moves["admission_changed"], moves["newly_harmful"],
                moves["stable_accept_correct_to_error"]) == (changes, new, hidden)
    print(f"Checked transfer table, stop decisions, replay counts, A3 cohorts, and {len(keys)} citation keys.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so verification assertions are active.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Regenerate the transfer table before checking")
    dest = P / "generated/tab2_transfer.tex"
    table = build_table()
    if parser.parse_args().write:
        dest.write_text(table)
    assert dest.read_text(encoding="utf-8") == table
    check()
