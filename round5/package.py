"""Assemble a separate anonymous candidate from a hash-pinned Round 4 ZIP."""
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from antigravity_factorial.src.build_unified_reviewer_zip import digest,pack
from round4 import check_release as screen

PIN='4eda0f1d873e62e4ca211504a99b54887cf38928db580d68c0e9018ecbed44ee'
EXTRA="""analyze.py gate.py test_stats.py verify.py source/test_gate.py source/annotations.py
source/access.py CLUSTER_DEPENDENCE.json PROVENANCE_AUDIT.json SOURCE_ELIGIBILITY.csv
PILOT_PROTOCOL.md LIMITATIONS.md CONFIRMATORY_DESIGN.md STATISTICAL_REPORT.md""".split()
UPDATE="""manuscript_unified/Ekyc.tex manuscript_unified/Ekyc.pdf
manuscript_unified/supplementary/supplementary_results_ekyc.tex
manuscript_unified/supplementary/supplementary_results_ekyc.pdf
manuscript_unified/supplementary/round3.tex manuscript_unified/supplementary/round5.tex
round2/verify.py round3/render.py round3/verify.py""".split()


def build(base):
    assert digest(base.read_bytes())==PIN
    with ZipFile(base) as z:
        items={p:z.read(p) for p in z.namelist() if p!="SHA256SUMS"}
    for path in UPDATE+["round5/"+p for p in EXTRA]:
        items[path]=(ROOT/path).read_bytes()
    items["README.md"]=items["README.md"].replace(b"64 pages",b"65 pages")+b"""
* Round 5 adds retrospective S42 on page 65. The same offline command
  runs round5/verify.py including locked-score checks and offline fixtures.
  Never run acquisition scripts in review. There is no external pilot result.
  Read round5/STATISTICAL_REPORT.md for interpretation. Protocol paths to
  Round 4 refer to the research checkout. The source screen is metadata only.
"""
    tag=b'    run("round3/verify.py")'
    assert items["verify_unified.py"].count(tag)==1
    items["verify_unified.py"]=items["verify_unified.py"].replace(tag,tag+b'\n    run("round5/verify.py")')
    items["SHA256SUMS"]="".join(f"{digest(x)}  {p}\n" for p,x in sorted(items.items())).encode()
    return items


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    base,out=map(Path,sys.argv[1:])
    assert not out.resolve().is_relative_to(ROOT) and not out.exists()
    expected=build(base)
    data=pack(expected)
    screen.PDFS[UPDATE[3]]=65
    counts=Counter()
    assert screen.unpack(data,counts)==expected
    with out.open("xb") as f:
        f.write(data)
    print("PASS screened",len(expected),"members plus",sum(v for (level,_),v in counts.items() if level),"nested")
    print(digest(data),out.name)
