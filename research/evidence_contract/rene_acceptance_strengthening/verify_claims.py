"""Check the v8 headline ledger against locked inputs, without OCR or network access."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V8 = ROOT/"manuscript_v8"
CSV = V8/"supplementary/csv"
REPLAY = HERE.parent/"g13/extension/se_testing/se08r_aggregate.json"
SCORES = ROOT/"replication/deidentified_field_scores_v2.jsonl.gz"
LOCKED, POST, HIST = "LOCKED_CONFIRMATORY", "POST_HOC_REANALYSIS", "HISTORICAL_DIAGNOSTIC"
SENS = "RETROSPECTIVE_SENSITIVITY"


def read(file):
    with file.open(newline="",encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def table(label):
    return next(CSV.glob(label+"_*.csv"))


def run(script, *args):
    subprocess.run([sys.executable, "-B",script,*args],cwd=ROOT,check=True)


def check(write):
    manifest = (HERE/"historical_manifest.sha256").read_text().splitlines()
    assert len(manifest) == 173
    for line in manifest:
        digest, path = line.split("  ",1)
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest, path
    run(V8/"check_v8.py")
    run(V8/"figures/draw.py")
    run(V8/"update_tables.py")
    run(HERE/"analysis/s8_proxy.py", "--scores", SCORES, "--cases", table("S8"))
    run(HERE/"artifact/audit.py")
    s = (V8/"main.tex").read_text()
    for phrase in ("13 previously correct fields", "3.34 percentage points", "Four crop pairs",
                   "five of eight", "134/137", "22.73", "11.17", "304 independent templates",
                   "7 of these 40", "8,502", "16.39", "25.60", "100 historical mobile crops"):
        assert phrase in s, phrase
    assert s.count(r"\Description{")==s.count(r"\includegraphics[")==4
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("claim_id manuscript_location claim_text metric dataset population comparison unit_of_analysis numerator denominator source_file source_key analysis_script evidence_category uncertainty verification_status notes".split())
    count = 0

    def add(loc, text, metric, pop, comparison, unit, numerator, denominator, file, key, category,
            uncertainty="Descriptive", status="AGGREGATE_CHECKED", notes="", script="verify_claims.py"):
        nonlocal count
        count += 1
        writer.writerow((f"C{count:02d}",loc,text,metric,pop.split("-")[0],pop,comparison,unit,
                         numerator,denominator,file.relative_to(ROOT),key,script,category,uncertainty,status,notes))

    field, capture, pid = read(table("S1"))[:3]
    assert [int(r["total"]) for r in (field,capture,pid)] == [1944,720,360]
    assert (int(field["col3"]),int(field["col2"])) == (78,13)
    assert round(100*(78-13)/1944,2)==3.34
    for label, value, num, den, unit in (
            ("Field regressions", "count", 13,1944,"field"),
            ("Recoveries", "count",78,1944,"field"),
            ("Accuracy gain 3.34 pp","accuracy delta",65,1944,"field"),
            ("Capture regressions","count",8,720,"capture"),
            ("Document regressions","count",5,360,"physical ID")):
        add("RQ1 / S1",label,value,"M20-CAP","v5 to v6",unit,num,den,table("S1"),"Panel A",LOCKED)
    policy = json.loads(REPLAY.read_bytes())["policies"]["common_presence"]
    original, both = (read(table("S1c"))[i] for i in (0,3))
    for r, n, cat in [(original,30,LOCKED),(both,1,POST)]:
        assert int(r["extra_errors"])==n and int(r["extra_correct"])==34
        add("Table 2 / S1C","Extra erroneous admissions","excess", "M20-CAP","same v6 scores","capture",n,720,
            table("S1c"),r["validation"],cat,"95% pp [2.89,5.45]" if n==30 else "95% pp [0,0.42]",
            notes="Published interval, private cluster inputs unavailable")
        add("Table 2 / S1C","Extra correct admissions","excess","M20-CAP","same v6 scores","capture",34,720,
            table("S1c"),r["validation"],cat)
    gate = policy["gate_only"]
    hidden = gate["event_detail"]["hidden"]
    assert (hidden["captures"],hidden["physical_ids"]) == (6,4)
    assert gate["movements"]["resolved_harmful"]==7
    for k,n,d in (("gate_only",6,9),("reader_swap_reader_specific_cutoff",5,8)):
        moves = policy[k]["movements"]
        assert (moves["stable_accept_correct_to_error"],moves["newly_harmful"])==(n,d)
        add("Figure 1 / Discussion","Hidden among newly erroneous","stable admissions","M20-CAP","v5 to v6",
            "capture",n,d,REPLAY,k+".movements",POST,notes="Six gate-only cases span four IDs")
    assert sum(r["mechanism"]=="case_only" for r in read(table("S8")))==2
    add("RQ4 / S8","Regression recurred on isolated crop","score linkage","M20-SHARED","v5 to v6",
        "matched crop",4,6,table("S8"),"Hidden 1,2,3,5",SENS,status="REPLAYED",notes="Unique by four rounded scores",
        script="analysis/s8_proxy.py")
    add("RQ4 / S8","Headroom decreased on reproduced errors","paired drop","M20-SHARED","v5 to v6",
        "matched crop",0,4,table("S8"),"Hidden 1,2,3,5",SENS,script="analysis/s8_proxy.py")
    fixed = read(table("S2"))
    assert [sum(int(r[k]) for r in fixed) for k in ("flat","fp")]==[134,137]
    add("RQ2 / S2","Fixed points flagged","pixel recall","M519-both","flat vs fixed","field-reader",134,137,
        table("S2"),"flat,fp",HIST,notes="Not recall over errors")
    assert len(set(r["engine"] for r in fixed))==5
    for row,pp in zip(read(HERE/"analysis/studio_influence.csv"),(-22.73,-11.17,-1.15),strict=True):
        assert round(float(row["delta_pp"]),2)==pp
        add("RQ2 / Figure 2",f"v6 AUROC delta {pp} pp","AUROC","M20-"+row["subset"],"T4 vs confidence",
            "crop",row["errors"],row["crops"],HERE/"analysis/studio_influence.csv",row["subset"],SENS,
            "Delete-one-error-ID range", "REPLAYED","Numerator counts errors", "analysis/sensitivity.py")
    tickets = read(table("S6"))
    support = [r for r in read(table("S7a")) if r["contrast"]=="A3" and r["budget_pct"]=="20"]
    assert (len(tickets),len(support),len(read(table("S7b")))) == (39,23,17)
    assert all(float(r["ci95_lo_pp"])<=0 for r in support if r["suite"].startswith("M519"))
    for desc,n,file in (("AP estimates",39,"S6"),("Supported pairs",23,"S7a"),("Suppressed",17,"S7b")):
        add("RQ3 / Figure 3",desc,"coverage","Mixed-4 panels","original pairs","direction",n,40,table(file),
            "suite,src,tgt",POST,notes="Panels overlap")
    plan = read(table("S10"))
    assert any(r["effect_pp"]=="10" and r["templates"]=="304" and r["power"]=="0.8" for r in plan)
    add("RQ3 / S10","304 templates for 10 pp at 80%","planning","M519-PROSP","joint vs old T4","template",304,"",
        table("S10"),"m=1","POWER_PLANNING",notes="Normal approximation")
    rev = [r for r in read(table("S11")) if r["original"]=="False"]
    assert len(rev)==40 and sum(r["conf_decision"]!=r["h_decision"] for r in rev)==7
    add("RQ2 / S11","Reversed decisions disagree","discordance","Mixed-4 panels","two guards","direction",7,40,
        table("S11"),"original=False",SENS)
    assert sum(int(r["calls"]) for r in read(table("S12")))==1800
    add("Discussion / S12","Repeated timing","timed calls","M519-historical","base and T2/T4","invocation",1800,100,
        table("S12"),"calls","DESCRIPTIVE_TIMING","Single host","AGGREGATE_CHECKED","100 crops repeated, no accuracy")
    for row in read(table("S13")):
        if (row["suite"],row["src"],row["tgt"],row["budget_pct"])==("M519-PROSP","rapid_v5","pp_v6","20"):
            assert int(row["reviews"])==65
            add("RQ3 / Figure 4",row["strategy"],"expected hits","M519-PROSP","v5 to v6","regression",
                row["expected_hits"],12,table("S13"),row["strategy"],POST,"S13 post-hoc intervals","REPLAYED",
                "65 reviews out of 327","analysis/queue.py")
    for row in read(table("S14")):
        if row["population"]=="M519-PROSP":
            add("RQ2 / S14",row["reader"]+" "+row["delta_pp"]+" pp","AUROC","M519-PROSP","T4 vs gated confidence",
                "crop","",750,table("S14"),row["reader"],POST,row["lo95_pp"]+" to "+row["hi95_pp"],"REPLAYED",
                "Unadjusted percentile","controls/cheap_baselines.py")
    ledger = HERE/"claim_ledger.csv"
    if write:
        ledger.write_bytes(out.getvalue().encode())
    assert ledger.read_bytes()==out.getvalue().encode()
    print("Checked",count,"ledger rows and",len(manifest),"historical files.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    check(parser.parse_args().write)
