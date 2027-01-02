"""Extend the pinned Round 5 candidate without modifying its bytes."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from antigravity_factorial.src.build_unified_reviewer_zip import digest,pack
from round4 import check_release as screen

PIN="90b9191fb264c3ddd5e5728b7f9fd63fd9bb5521f8065dd8f81e313fc4d2b442"
EXTRA="""CLUSTER_ANALYSIS.json DATASET_MANIFEST.json EST_PROTOCOL.md ID_PROTOCOL.md PROTOCOL.md
RESULT_BY_DATASET.csv SOURCE_ELIGIBILITY.csv EXTERNAL_VALIDATION_REPORT.md README.md
cord.py est.py execute.py fetch.py identity.py idspace_pins.json report.py verify.py
logs/verify.log SHA256SUMS""".split()
for cohort in ("cord","idspace","idnet"):
    EXTRA.extend([f"data/{cohort}/lock.json",f"data/{cohort}/scores.jsonl",f"logs/{cohort}.log"])
UPDATE="""manuscript_unified/Ekyc.tex manuscript_unified/Ekyc.pdf
manuscript_unified/supplementary/supplementary_results_ekyc.tex
manuscript_unified/supplementary/supplementary_results_ekyc.pdf
manuscript_unified/supplementary/extension.tex manuscript_unified/supplementary/round6.tex
round2/verify.py round3/verify.py round5/verify.py""".split()


def build(base):
    assert digest(base.read_bytes())==PIN
    with ZipFile(base) as z:
        files={p:z.read(p) for p in z.namelist() if p!="SHA256SUMS"}
    for path in UPDATE+["round6/"+p for p in EXTRA]:
        files[path]=(ROOT/path).read_bytes()
    files["README.md"]=files["README.md"].replace(b"65 pages",b"66 pages").replace(
        b"There is no external pilot result.",b"Round 5 has no external pilot result.")+b"""
* S43 (page 66) adds cross-domain receipts and two synthetic ID checks.
  For this update alone run python -B offline.py round6/verify.py.
  See round6/README.md for the row schema and replay boundary.
  The numeric evidence does not include images, text or model files.
"""
    tag=b'    run("round5/verify.py")'
    assert files["verify_unified.py"].count(tag)==1
    files["verify_unified.py"]=files["verify_unified.py"].replace(tag,tag+b'\n    run("round6/verify.py")')
    files["SHA256SUMS"]="".join(f"{digest(x)}  {p}\n" for p,x in sorted(files.items())).encode()
    return files


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    base,out=map(Path,sys.argv[1:])
    assert not out.resolve().is_relative_to(ROOT) and not out.exists()
    expected=build(base)
    data=pack(expected)
    screen.PDFS[UPDATE[3]]=66
    counts=Counter()
    assert screen.unpack(data,counts)==expected
    with out.open("xb") as f:
        f.write(data)
    print("PASS screened",len(expected),"members plus",sum(v for (level,_),v in counts.items() if level),"nested")
    print(digest(data),out.name)
