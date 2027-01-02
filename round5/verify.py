"""Reproduce S42, validate the paper and run the metadata-only fixtures."""
from pathlib import Path
import json
import subprocess
import sys
import analyze as a

HERE=a.HERE
M=a.ROOT/"manuscript_unified"


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for path in ("test_stats.py","source/test_gate.py"):
        subprocess.run([sys.executable,"-B",HERE/path],check=True)
    x=a.calculate()
    assert x==json.loads((HERE/"CLUSTER_DEPENDENCE.json").read_text())
    r=x["results"]["doc_SM"]
    m=x["results"]["fact_SM_C00"]
    assert r["scenes_crossing_layouts"]==206
    assert m["within_ID_field"]["unordered_pairs"]==124
    assert m["within_ID_field"]["both_events"]==1
    assert [m[k] for k in ("old","joint","shared")]==[6,6,4]
    p=json.loads((HERE/"PROVENANCE_AUDIT.json").read_text())
    assert p["pilot_protocol_sha256"]==a.digest(HERE/"PILOT_PROTOCOL.md")
    assert p["external_ocr_runs"]==0 and p["external_pilot"]=="BLOCKED_INPUT"
    assert not any((HERE/n).exists() for n in ["PILOT_RESULTS.csv","POWER_ANALYSIS.csv"])
    def pages(f):
        return subprocess.check_output(["pdftotext","-layout",f,"-"],text=True).rstrip().split("\f")
    main=pages(M/"Ekyc.pdf")
    supp=pages(M/"supplementary/supplementary_results_ekyc.pdf")
    assert len(main)==12 and len(supp)==66 and "References" in main[10]
    assert all(t in main[9] for t in ("S42","206","4.00","37.18","https://figshare.com/s/b390ba15b1eb5ce78a17"))
    text=supp[64].replace("−","-")
    assert all(t in text for t in ("S42.","83/1,568","8/9","7/33","206","495","250"))
    for info in [*r["grouping"].values(),*m["grouping"].values(),dict(paired=r["crossed"])]:
        if "design_effect" in info:
            assert format(info["design_effect"],".2f") in text
        for row in info["paired"].values():
            for value in row["interval_pp"]:
                assert format(value,".2f") in text, value
    print("PASS S42, locked caches, 10000 draws per grouping, no pilot claim")


if __name__=="__main__":
    main()
