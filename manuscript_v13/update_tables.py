"""Generate S13–S14 and cross-check v8 paired estimates against S7a."""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUP = HERE/"supplementary"
AUDIT = HERE.parent/"research/evidence_contract/rene_acceptance_strengthening"
NAMES = dict(rapid_v4="PP-OCRv4", rapid_v5="PP-OCRv5", pp_v6="PP-OCRv6",
             tesseract_v5="Tesseract", easyocr_en_g2="EasyOCR")
LABELS = dict(random="Uniform", old_conf="Old confidence", new_risk="Candidate uncertainty",
              j_conf="Confidence product", diff_conf="Confidence drop", old_h_opt="Old T4",
              j_codh_t2_fast="Joint T2", j_codh_t4="Joint T4")


def rows(path):
    with path.open(newline="") as f:
        # Translate the historical source key at the import boundary.
        legacy = "m519_prosp".upper().replace("_","-")
        return list(csv.DictReader(line.replace(legacy,"M519-REUSE") for line in f))


def key(row):
    return tuple(row[k] for k in ("suite","src","tgt","budget_pct","strategy"))


def generate():
    result = {}
    comp = rows(AUDIT/"analysis/regression_prioritization_comparison.csv")
    cost = rows(AUDIT/"analysis/cost_effectiveness.csv")
    assert len(comp) == len(cost) == 936
    lookup = {key(a): (a,b) for a,b in zip(comp,cost) if key(a)==key(b)}
    assert len(lookup) == 936
    for row in rows(SUP/"csv/S13_review_yield.csv"):
        a,b = lookup[key(row)]
        for k in ("expected_hits", "missed", "gain_vs_old_conf", "gain_vs_old_h"):
            assert abs(float(b[k])-float(row[k])) < 1e-7
    for row in rows(SUP/"csv/S7a_bootci_23_supported_10_20_30.csv"):
        method = "j_codh_t2_fast" if row["contrast"]=="A2" else "j_codh_t4"
        ref = "old_h_opt" if row["contrast"]=="A3" else "old_conf"
        a,_ = lookup[key(dict(row,strategy=method))]
        for k,t in (("est_pp","delta_pp"),("ci95_lo_pp","lo"),("ci95_hi_pp","hi")):
            assert abs(float(a[t+"_vs_"+ref])-float(row[k])) <= .000051, row
    table = []
    for code,name in LABELS.items():
        a,b = lookup["M519-REUSE","rapid_v5","pp_v6","20",code]
        ap,ppv = [float(a[k]) for k in ("expected_ap","precision")]
        h = float(b["expected_hits"])
        vals = tuple(float(a[k+"_vs_old_conf"]) for k in ("delta_pp","lo","hi"))
        delta = "---" if code=="old_conf" else "$%+.1f$ [$%+.1f, %+.1f$]" % vals
        table.append(f"{name} & {ap:.3f} & {ppv:.3f} & {h:.2f} & {12-h:.2f} & {delta} & "+b["extra_calls_max_queue"]+r" \\")
    result[SUP/"yield_rows.tex"] = ("\n".join(table)+"\n").encode()
    controls = AUDIT/"controls"
    points = rows(controls/"cheap_baselines_results.csv")
    contrasts = rows(controls/"cheap_baselines_contrasts.csv")
    idx = {(r["population"],r["reader"],r["code"]):float(r["auroc"]) for r in points if r["code"] in ("B0","B2","B6")}
    table = []
    csvrows = ["population,reader,confidence_auroc,gated_confidence_auroc,na_t4_auroc,delta_pp,lo95_pp,hi95_pp"]
    for r in contrasts:
        if (r["first"],r["second"],r["metric"]) != ("B6","B2","auroc"):
            continue
        p,e = r["population"],r["reader"]
        a,b,c = [idx[p,e,i] for i in ("B0","B2","B6")]
        d,l,u = [100*float(r[k]) for k in ("first_minus_second","lo95","hi95")]
        assert abs((c-b)*100-d)<1e-7
        csvrows.append(",".join(map(str,(p,e,a,b,c,round(d,8),round(l,8),round(u,8)))))
        if table and len(table)%6==5:
            table.append(r"\midrule")
        display = p
        table.append(f"{display} & {NAMES[e]} & {a:.4f} & {b:.4f} & {c:.4f} & "+("$%+.2f$ & $[%+.2f, %+.2f]$" % (d,l,u))+r" \\")
    assert len(csvrows)==21
    result[SUP/"controls_rows.tex"] = ("\n".join(table)+"\n").encode()
    result[SUP/"csv/S14_gated_confidence.csv"] = ("\n".join(csvrows)+"\n").encode()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for target, data in generate().items():
        if args.write:
            target.write_bytes(data)
        assert target.read_bytes()==data, target
    print("S13–S14 and S7a cross-checks passed.")
