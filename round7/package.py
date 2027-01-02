"""Build a separate candidate, keeping previous archives intact."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from antigravity_factorial.src.build_unified_reviewer_zip import digest,pack
from round4 import check_release as screen

PIN='1e4c53b8b6c929aad0854965d11cca19988caad32ba4fb1a09aac5df4931adac'
FILES="""README.md SHA256SUMS optional_inputs.json inventory.py mechanism.py
matrix.csv contrast.json interpolation.py warp.jsonl snap.py snap.jsonl attention.py
attention.jsonl mechanisms.json verify.py""".split()
UPDATE="""round2/render.py manuscript_unified/Ekyc.tex manuscript_unified/Ekyc.pdf
manuscript_unified/supplementary/round2.tex
manuscript_unified/supplementary/supp_delta_and_g4.tex
manuscript_unified/supplementary/supplementary_results_ekyc.pdf""".split()


def bundle(src):
    assert digest(src.read_bytes())==PIN
    with ZipFile(src) as z:
        data={k:z.read(k) for k in z.namelist() if k!='SHA256SUMS'}
    for name in UPDATE+['round7/'+x for x in FILES]:
        data[name]=(ROOT/name).read_bytes()
    data['README.md']+=b"""
* Round 7 replaces the S40A comparison inventory and adds A3 controls.
  For this update run python -B offline.py round7/verify.py.
  Read round7/README.md for the evidence and limitations.
"""
    marker=b'    run("round6/verify.py")'
    assert data['verify_unified.py'].count(marker)==1
    data['verify_unified.py']=data['verify_unified.py'].replace(marker,marker+b'\n    run("round7/verify.py")')
    data['SHA256SUMS']=''.join(f'{digest(b)}  {n}\n' for n,b in sorted(data.items())).encode()
    return data


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    src,dest=map(Path,sys.argv[1:])
    assert not dest.resolve().is_relative_to(ROOT) and not dest.exists()
    expected=bundle(src)
    output=pack(expected)
    screen.PDFS['manuscript_unified/supplementary/supplementary_results_ekyc.pdf']=66
    count=Counter()
    assert screen.unpack(output,count)==expected
    with dest.open('xb') as f:
        f.write(output)
    print('PASS screened',len(expected),'files',sum(n for (level,_),n in count.items() if level),'nested')
    print(digest(output),dest.name)
