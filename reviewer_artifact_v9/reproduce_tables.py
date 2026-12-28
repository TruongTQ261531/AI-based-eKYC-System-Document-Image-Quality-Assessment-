"""Reconstruct rounded paper tables, compare keyed cells and emit CSVs."""
import csv
import json
from pathlib import Path
from figures import draw
from scripts.transfer import build_table, PANELS

if not __debug__:
    raise RuntimeError("Use Python without -O for verification.")
ROOT = Path(__file__).resolve().parent
REF = ROOT/"reference"
OUT = ROOT/"results"
DATA = ROOT/"data"
NAMES = dict(zip(draw.ENGINES, ("PP-OCRv4","PP-OCRv5","PP-OCRv6","EasyOCR","Tesseract v5.5")))


def reference(tag):
    path, = REF.glob(tag+"_*.csv")
    return path


def rows(tag):
    return draw.read_csv(reference(tag))


def write(tag, table):
    """Exact rounding parity. Compare unordered rows, retaining duplicates."""
    path = reference(tag)
    with path.open(newline="") as stream:
        header, *expected = csv.reader(stream)
    actual = [list(map(str, row)) for row in table]
    if sorted(actual) != sorted(expected):
        raise ValueError((tag, next((r for r in actual if r not in expected), len(actual)),
                          next((r for r in expected if r not in actual), len(expected))))
    # Keep placeholders in the historical reference only.
    if tag == "S5b":
        for row in actual:
            for j in range(4, len(row), 3):
                if row[j] == "1":
                    row[j-1] = ""
    with (OUT/path.name).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows([["" if s.lower()=="nan" else s for s in r] for r in actual])


def replay_table():
    replay = json.loads(draw.REPLAY.read_bytes())
    table, paper = [], []
    for label in ("none", "common", "presence", "common_presence"):
        pair = replay["policies"][label]["same_target_cutoff_transfer_vs_requalified"]
        before, after = [pair[key]["accepted_risk"] for key in ("before", "after")]
        a,b,c,d = before["d"], before["n"], after["d"], after["n"]
        ci = pair["paired_differences"]["harmful_prevalence"]["descriptive_95"]
        delta = b-d
        table.append([label,a-b,b,c-d,d,delta,a-b-c+d,
                      f"{100*delta/replay['capture_count']:.2f}",
                      *(f"{-100*x:.2f}" if round(-100*x,2) else "0.00" for x in reversed(ci))])
        paper.append([label,f"{b}/{a}",f"{d}/{c}",delta,a-b-c+d])
    write("S1c", table)
    with (OUT/"replay.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["validation","transfer","refit","extra_errors","extra_correct"],*paper])


def score_tables(study):
    s2, s3, s4, s9 = [], [], [], []
    def metrics(r, names):
        return [f"{r['metrics'][name][metric]:.4f}" for name in names for metric in ("auroc","aurc")]
    t4 = "OUR_na_codh_t4_bin"
    for key, engine in NAMES.items():
        for suite, source in zip(PANELS, ("m519_prosp", "m519")):
            r = study[source]["h1_h2_field_prediction"][key]
            fp, nf = r["null_exact_fixed_points"], r["null_exact_fp_nonflat"]
            raw, zero = [r["contrasts"]["na_t4_vs_"+x]["auroc"] for x in ("raw_ab_codh","0q_flat_filter")]
            s2.append([suite,engine,fp,fp-nf,nf,*metrics(r,["ABL_ab_codh_raw",t4,"ABL_0q_flat_filter"]),
                       f"{100*raw['diff']:+.2f}",f"{raw['p_holm']:.4f}",f"{100*zero['diff']:+.2f}",
                       f"{zero['p_two_sided']:.4f}", f"{zero['p_holm']:.4f}"])
            if source == "m519_prosp":
                names = [k[:-6] for k in rows("S3")[0] if k.endswith("_auroc")]
                s3.append([engine,f"{100*r['accuracy']:.2f}",*metrics(r,names)])
        for label, suffix in (("Shared","_shared"), ("All-1644","_all_1644")):
            r = study["m20"]["h1_h2_field_prediction"+suffix][key]
            taxonomy = study["m20"]["h5_residual_taxonomy"+("" if label=="Shared" else suffix)][key]
            row = [engine,label,f"{100*r['accuracy']:.2f}",*metrics(r,["B2_native_conf",t4,"OUR_hybrid_stream_t4"])]
            for name in ("na_t4_vs_native_conf","hybrid_stream_t4_vs_conf"):
                c = r["contrasts"][name]["auroc"]
                row += [f"{100*c['diff']:+.2f}",f"{c['p_holm']:.4f}"]
            s4.append([*row,taxonomy["non_optical_in_high_headroom"],taxonomy["high_headroom_errors_ge_065"],
                       f"{100*taxonomy['non_optical_fraction']:.2f}"])
        t = study["m519_prosp"]["latency_seconds"][key]
        values = [t[c]/750 for c in ("base","null_probe","ab_codh")]
        s9.append([engine,*(f"{x:.6f}" for x in [*values,sum(values)]),f"{sum(values)/values[0]:.4f}"])
    for tag, table in zip(("S2","S3","S4","S9"), (s2,s3,s4,s9)):
        write(tag,table)


def transfer_tables(study):
    s5a, s5b, s6 = [], [], []
    for suite, source, suffix in zip(PANELS,("m519_prosp","m519","m20","m20"), ("","","","_all_1644")):
        r = study[source]["h3_transfer_and_circuit_breaker"+suffix]["alpha_0.05"]["summary"]
        for subset in ("same_family","all_pairs"):
            row = [suite, subset]
            for i, name in enumerate(("na_codh_t4_bin__guarded_uaha","na_codh_t2_fast__guarded_uaha",
                                      "native_conf__raw_transfer")):
                s = r[subset][name]
                row.append(s["collapsed_or_halted"])
                if not i:
                    row.append(s["n_pairs"])
                row.extend(f"{100*s[col]:.2f}" for col in ("mean_cov","mean_violation","max_violation","mean_safe_cov_tol2pp"))
            s5a.append(row)
        for pair in study[source]["h4_regression_triage"+suffix]["full_observable_3way_queue"]:
            if pair.get("status") == "too_sparse":
                continue
            row = [suite,*(pair[k] for k in ("src","tgt","capability_regime","n_ce","n_ec","n_ee")),
                   pair["boot_j4_vs_j_conf_ap"]["min_class_clusters"]]
            for metric, count in (("r20",3),("pr_auc",4)):
                row += [f"{pair['metrics'][m][metric]:.4f}" for m in ("j_codh_t4","old_h_opt","old_conf","j_conf")[:count]]
            for name in ("j_conf","diff_conf","old_conf","old_h"):
                c = pair["boot_j4_vs_"+name+"_ap"]
                row += [f"{100*c['diff']:+.2f}", "nan" if c["underpowered_suppressed"] else c["p_holm"]]
            s6.append(row)
    for direction, data in study["cross_dataset_transfer"].items():
        for key, engine in NAMES.items():
            row = [direction,engine]
            for method in ("na_codh_t4_bin","na_codh_t2_fast","na_fixed_tta_bin","native_conf"):
                s = data[key]["alpha_0.05"][method]
                row += [f"{100*s['tgt_cov']:.2f}",f"{100*s['tgt_risk']:.2f}",s["collapsed"]]
            s5b.append(row)
    write("S5a",s5a)
    write("S5b",s5b)
    write("S6",s6)
    text = build_table()
    assert text == (REF/"tab2_transfer.tex").read_text()
    (OUT/"tab2_transfer.tex").write_text(text)


def interval_tables(result):
    supported, suppressed = [], []
    contrasts = ("J-CODH T4 minus OLD CONF","J-CODH T2 minus OLD CONF","J-CODH T4 minus OLD H")
    for suite, panel in zip(PANELS,result["panels"],strict=True):
        for pair in panel["pairs"]:
            base = [suite,*(pair[k] for k in ("source","target","disagreements","c_to_e",
                                             "positive_c_to_e_clusters","negative_clusters"))]
            if min(base[-2:]) < 10:
                suppressed.append([*base,pair["status"]])
                continue
            for budget in (10,20,30):
                for i,name in enumerate(contrasts,1):
                    c = pair["paired_delta_ci95"][name][f"delta_recall_at_{budget}_pct"]
                    supported.append([*base,budget,"A"+str(i),
                                      *(f"{100*c[k]:+.4f}" for k in ("estimate","ci95_low","ci95_high"))])
    assert (len(supported),len(suppressed)) == (207,17)
    write("S7a",supported)
    write("S7b",suppressed)


def controls(folder):
    key = lambda r: (r["population"], r["reader"])
    scores = {(key(r), r["code"]): r["auroc"] for r in draw.read_csv(folder/"cheap_baselines_results.csv")}
    estimates = []
    for r in draw.read_csv(folder/"cheap_baselines_contrasts.csv"):
        if (r["first"],r["second"],r["metric"]) == ("B6","B2","auroc"):
            estimates.append([*key(r),*(scores[key(r),code] for code in ("B0","B2","B6")),
                              *(round(100*float(r[k]),8) for k in ("first_minus_second","lo95","hi95"))])
    assert len(estimates) == 20
    write("S14",estimates)


def main():
    OUT.mkdir(exist_ok=True)
    study = json.loads(draw.STUDY.read_bytes())
    controls(REF)
    replay_table()
    cases = study["m20"]["end_to_end_and_se10"]
    audit = []
    for i,r in enumerate(cases["se10_hidden_forensic"]+cases["se10_marginal_forensic"],1):
        role = r["roles"]["id_number"]
        audit.append([f"Hidden {i}" if i<=6 else "Separate marginal",r["document_type"],r["modality"],
                      role["error_mechanism"], *("null" if role[k] is None else role[k] for k in
                      ("v5_h_opt_bin","v6_h_opt_bin","v5_tok_conf","v6_tok_conf")),r["g6_doc_conf"],role["box_owner_v6"]])
    write("S8",audit)
    score_tables(study)
    transfer_tables(study)
    interval_tables(json.loads((DATA/"fixed_budget_bootstrap_results_v2.json").read_bytes()))
    _, text = draw.yield_data()
    assert reference("S13").read_bytes() == text.encode()
    (OUT/reference("S13").name).write_bytes(text.encode())
    print("Reconstructed S1c, S2–S9, S13–S14, replay and cutoff transfer.")


if __name__ == "__main__":
    main()
