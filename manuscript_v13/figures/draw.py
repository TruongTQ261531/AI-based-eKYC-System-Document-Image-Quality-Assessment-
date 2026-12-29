"""Generate standalone vector figures from the locked replay, AUROC and S7a inputs."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EVIDENCE = ROOT / "research/evidence_contract"
CSV = HERE.parent / "supplementary/csv"
REPLAY = EVIDENCE / "g13/extension/se_testing/se08r_aggregate.json"
STUDY = EVIDENCE / "novelty_expansion/confirmatory_novelty_aggregate.json"
TRIAGE = CSV / "S6_triage_39_pairs.csv"
INTERVALS = CSV / "S7a_bootci_23_supported_10_20_30.csv"
DEPTH = (ROOT/"reviewer_artifact_v11") / "cost_analysis/depth_matched.csv"
LOCK = {
    DEPTH: "e1a939702d9569384cf75ec2a9430c8f2499bfac2ca0699f80f62cd0d08bf2f8",
    REPLAY: "34cb7564a8ca1f20b2210e27e6039522688b520af5cd51e575a51a73397e6d29",
    STUDY: "4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a",
    TRIAGE: "7995636980c387ab508d1519ce6e0e0ad8614837fe988dfe251ed093f4e81a3c",
    INTERVALS: "43e6a65b3b76a7821141a5d97d90537845acce27220a8583e6bcd9ce9dbc9bc6",
}
ENGINES = dict(rapid_v4="v4", rapid_v5="v5", pp_v6="v6", easyocr_en_g2="Easy", tesseract_v5="Tess.")
FIGURES = ("workflow", "ranking", "forest", "yield")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(name, *args):
    return "\\" + name + "".join("{" + str(x) + "}" for x in args) + "\n"


def workflow():
    policy = json.loads(REPLAY.read_bytes())["policies"]["common_presence"]["gate_only"]
    moves = policy["movements"]
    new = moves["newly_harmful"]
    hidden = moves["stable_accept_correct_to_error"]
    assert (new, hidden, moves["admission_changed"]) == (9, 6, 47)
    return "".join(r"\def\%s{%d}" % (key, value) + "\n" for key, value in [
        ("NewErrors", new), ("ChangedErrors", new-hidden), ("HiddenErrors", hidden)])


def ranking():
    data = json.loads(STUDY.read_bytes())
    panels = (data["m519_prosp"]["h1_h2_field_prediction"],
              data["m20"]["h1_h2_field_prediction_shared"])
    lines = []
    for panel, (scores, zero, scale, edge) in enumerate(zip(panels, (127, 426), (11.25, 3.15), (278, 497))):
        for row, engine in enumerate(ENGINES):
            for index, metric in enumerate(("na_t4_vs_native_conf", "hybrid_stream_t4_vs_conf")):
                result = scores[engine]["contrasts"][metric]["auroc"]
                point, low, high = [100 * result[k] for k in ("diff", "ci_lo", "ci_hi")]
                assert (-4 if panel == 0 else -40) <= low <= point <= high <= 10
                color = ("petrol", "rust")[index]
                fill = color if result["p_holm"] < .05 else "white"
                x, left, right = [round(zero + val*scale, 4) for val in (point, low, high)]
                lines.append(command("ranking", x, 27+row*27+11*index, left, right,
                                     color, fill, 1-index, edge, f"{point:+.2f}"))
    assert len(lines) == 20
    return "".join(lines)


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        # Translate the historical source key at the import boundary.
        legacy = "m519_prosp".upper().replace("_","-")
        return list(csv.DictReader(line.replace(legacy,"M519-REUSE") for line in stream))


def key(row):
    return row["suite"], row["src"], row["tgt"]


def same(pair):
    return all(ENGINES[k].startswith("v") for k in pair[1:])


def forest():
    regimes = {key(r): r["regime"] for r in read_csv(TRIAGE)}
    intervals = {}
    for row in read_csv(INTERVALS):
        if row["budget_pct"] == "20" and row["contrast"] in ("A1", "A3"):
            assert min(int(row["k_ce"]), int(row["k_non"])) >= 10
            contrasts = intervals.setdefault(key(row), {})
            assert row["contrast"] not in contrasts
            contrasts[row["contrast"]] = row
    assert len(intervals) == 23 and sum(map(same, intervals)) == 4
    lines = []
    for i, pair in enumerate(sorted(intervals, key=lambda k: not same(k))):
        panel, src, tgt = pair
        y = 42.75 + 13.5*i if i < 4 else 112.625 + 13.25*(i-4)
        lines.append(command("swap", y, panel, ENGINES[src], ENGINES[tgt]))
        degrading = int(regimes[pair] == "degrading")
        for contrast, zero, edge in (("A1", 195, 317), ("A3", 377, 499)):
            r = intervals[pair][contrast]
            point, low, high = [float(r[k]) for k in ("est_pp", "ci95_lo_pp", "ci95_hi_pp")]
            assert -50 <= low <= high <= 100 and -50 <= point <= 100
            color = "petrol" if low > 0 else "rust" if high < 0 else "slate"
            x, left, right = [round(zero + val*.9, 5) for val in (point, low, high)]
            lines.append(command("effect", x, y, left, right, color, degrading, edge,
                                 f"{point:+.1f}" if abs(point) >= .05 else "0.0"))
    lines.append(r"\family{420}{M519-REUSE \quad\mdseries Expected hits at 20\% of disagreements, averaging boundary ties}"+"\n")
    for i, name in enumerate(["Swap", "Reviews", "Old conf.", "Old T2", "Joint T2", "Joint T4"]):
        lines.append(r"\node[head] at (%d,439){%s};"%(42+84*i,name)+"\n")
    for j, (tag,rows) in enumerate(focal_rows()):
        for i,value in enumerate([tag,*rows]):
            lines.append(r"\node at (%d,%d){%s};"%(42+84*i,454+j*14,value)+"\n")
    return "".join(lines)


def focal_rows():
    pairs=json.loads(STUDY.read_bytes())["m519_prosp"]["h4_regression_triage"]["full_observable_3way_queue"]
    for src,tgt in [("rapid_v4","rapid_v5"),("rapid_v5","pp_v6")]:
        pair,=[p for p in pairs if (p["src"],p["tgt"])==(src,tgt)]
        r,=[r for r in read_csv(DEPTH) if (r["panel"],r["src"],r["tgt"],r["pct"])==("M519-REUSE",src,tgt,"20")]
        def hits(k):
            return round(pair["metrics"][k]["r20"]*pair["n_ce"],6)
        assert hits("j_codh_t2_fast")==float(r["joint_hits"])
        yield ENGINES[src]+r" $\to$ "+ENGINES[tgt],[r["reviews"],f"{hits('old_conf'):g}",r["old_hits"],r["joint_hits"],f"{hits('j_codh_t4'):g}"]


def yield_data():
    """Expected hits in a score tie, using the historical nearest-even budget."""
    data = json.loads(STUDY.read_bytes())
    suites = [("M519-REUSE", "m519_prosp", ""), ("M519-TEST", "m519", ""),
              ("M20-SHARED", "m20", ""), ("M20-ALL1644", "m20", "_all_1644")]
    strategies = [("old_conf", "Old confidence", 0), ("old_h_opt", "Old H (T4)", 13),
                  ("j_codh_t2_fast", "Joint T2", 14), ("j_codh_t4", "Joint T4", 26),
                  ("j_conf", "Joint confidence", 0), ("diff_conf", "Confidence drop", 0),
                  ("random", "Uniform", 0)]
    out = io.StringIO()
    csvout = csv.writer(out, lineterminator="\n")
    csvout.writerow("suite src tgt family regime disagreements regressions budget_pct reviews "
                    "strategy expected_hits missed recall precision max_extra_per_field "
                    "max_extra_queue gain_vs_old_conf gain_vs_old_h max_calls_per_gain_vs_old_conf".split())
    depth = read_csv(DEPTH)
    lines = []
    focal = [("rapid_v4", "rapid_v5", 406, 35), ("rapid_v5", "pp_v6", 327, 12)]
    for si, (suite, source, suffix) in enumerate(suites):
        pairs = data[source]["h4_regression_triage"+suffix]["full_observable_3way_queue"]
        assert len(pairs) == 10
        for pair in pairs:
            src, tgt = pair["src"], pair["tgt"]
            n, events = pair["n_disagreements"], pair["n_ce"]
            assert n == events + pair["n_ec"] + pair["n_ee"]
            focus = (src, tgt, n, events)
            if pair.get("status") == "too_sparse":
                assert (suite, src, tgt, events) == ("M519-REUSE", "easyocr_en_g2", "pp_v6", 1)
                continue
            for bi, pct in enumerate((10, 20, 30)):
                k = max(1, round(pct/100*n))
                metrics = pair["metrics"]
                hits = {name: events*m[f"r{pct}"] for name, m in metrics.items()}
                hits["random"] = k*events/n
                for ri, (name, label, calls) in enumerate(strategies):
                    h = hits[name]
                    if name != "random":
                        assert abs(h-k*metrics[name][f"p{pct}"]) < 1e-7
                    gain = h-hits["old_conf"]
                    extra = calls*n
                    csvout.writerow([suite, src, tgt, pair["pair_type"], pair["capability_regime"],
                                     n, events, pct, k, name, round(h, 8), round(events-h, 8),
                                     round(h/events, 8), round(h/k, 8), calls, extra,
                                     round(gain, 8), round(h-hits["old_h_opt"], 8),
                                     round(extra/gain, 6) if gain > 1e-8 else ""])
                    if si or focus not in focal or ri >= 4:
                        continue
                    x = 123 + focal.index(focus)*192 + 64*bi
                    y = 53.5 + (ri + int(ri>0))*21
                    if x == 123:
                        lines.append(r"\node[anchor=west] at (5,%s){%s};" % (y, label) + "\n")
                        lines.append(r"\node at (96,%s){%s};" % (y, calls) + "\n")
                    if ri == 0:
                        lines.append(r"\node at (%s,158){%s};" % (x+29, k) + "\n")
                    lines.append(command("yieldcell", x, y, round(34*h/events, 5), f"{h:.1f}"))
                    if ri==0:
                        r,=[r for r in depth if (r["panel"],r["src"],r["tgt"],r["pct"])==(suite,src,tgt,str(pct))]
                        assert (k,events)==(int(r["reviews"]),int(r["events"]))
                        o=float(r["old_hits"])
                        lines.append(command("yieldcell", x,74.5,round(34*o/events,5),f"{o:.1f}"))
    assert len(lines) == 44 and len(out.getvalue().splitlines()) == 820
    return "".join(lines), out.getvalue()


def build():
    # TeX outputs stay in a temporary directory until all four files compile.
    with tempfile.TemporaryDirectory() as folder:
        for name in FIGURES:
            subprocess.run(["pdflatex", "-halt-on-error", "-interaction=batchmode",
                            "-output-directory", folder, name+".tex"], cwd=HERE, check=True,
                           env=dict(os.environ, SOURCE_DATE_EPOCH="1798329600", FORCE_SOURCE_DATE="1"))
            log = (Path(folder)/(name+".log")).read_text(errors="replace")
            if any(s in log for s in ("Overfull", "Missing character", "Warning:")):
                raise ValueError([line for line in log.splitlines() if any(
                    s in line for s in ("Overfull", "Missing character", "Warning:"))])
        for name in FIGURES:
            path = Path(folder)/(name+".pdf")
            (HERE/path.name).write_bytes(path.read_bytes())


def main(write):
    if not __debug__:
        raise RuntimeError("Verification requires Python assertions.")
    for path, digest in LOCK.items():
        assert sha(path) == digest, path.name
    bars, table = yield_data()
    export = CSV/"S13_review_yield.csv"
    if write:
        export.write_bytes(table.encode())
    assert export.read_bytes() == table.encode()
    for name, text in (("yield", bars), ("replay", workflow()), ("ranking", ranking()), ("forest", forest())):
        target = HERE/(name+"-values.tex")
        if write:
            target.write_bytes(text.encode())
        assert target.read_bytes() == text.encode(), target
    if write:
        build()
    manifest = {
        "source_sha256": {k.name: v for k, v in LOCK.items()},
        "tikz_sha256": {f.name: sha(f) for f in sorted(HERE.glob("*.tex"))},
        "figures": [{"file": n+".pdf", "sha256": sha(HERE/(n+".pdf"))} for n in FIGURES],
        "auroc_intervals": 20, "paired_recall_intervals": 46, "pooled_estimate": False,
    }
    output = HERE/"asset_manifest.json"
    if write:
        output.write_text(json.dumps(manifest, indent=2)+"\n")
    assert json.loads(output.read_bytes()) == manifest
    print("Verified replay, 20 AUROC intervals and 46 Recall@20% intervals and 819 yield rows.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", action="store_true", help="Regenerate values, PDFs and manifest.")
    main(cli.parse_args().build)
