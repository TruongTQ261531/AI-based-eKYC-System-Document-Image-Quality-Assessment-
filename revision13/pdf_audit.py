"""Check displayed measurements against the regenerated tables and paragraphs."""
from pathlib import Path
import re
import unicodedata
import pymupdf as fitz

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PAPER=ROOT/'manuscript_v13'
if not PAPER.exists():
    PAPER=ROOT/'paper'


def flat(s):
    s=unicodedata.normalize('NFKC',s)
    return re.sub(r'[\s\u00ad]+','',s.replace('−','-').replace('—','---').replace('–','--'))


def latex(s):
    s=re.sub(r'\\texttt\{([^}]+)\}',r'\1',s)
    return flat(s.replace(r'\to','→').replace('$','').replace(' & ',' ').replace(r'\%','%')
        .replace(r'\,',' ').replace(r'\_','_').replace('~',' '))


def verify():
    main=PAPER/'Ekyc.pdf' if (PAPER/'Ekyc.pdf').exists() else ROOT/'Ekyc.pdf'
    supp=main.parent/('supplementary/' if main.parent==PAPER else '')/'supplementary_results_ekyc.pdf'
    body=' '.join(p.get_text() for p in fitz.open(main))
    extra=[p.get_text() for p in fitz.open(supp)]
    pages=[flat(t) for t in extra]
    count={}
    section=None
    for line in (text for name in ('extension','release_checks')
                 for text in (PAPER/'supplementary'/(name+'.tex')).read_text().splitlines()):
        title=re.search(r'section\*\{(S\d+[abc]?)\.',line)
        if title:
            section=title[1]
            count[section]=0
            page,=[i for i,t in enumerate(extra) if re.search('^'+section+r'\. ',t,re.M)]
        if ' & ' not in line or not line.endswith(r'\\'):continue
        row=latex(line[:-2])
        assert row in pages[page],(section,row)
        count[section]+=1
    assert all(count.get(k,0)>0 for k in ('S30','S31','S32','S33','S33a','S33b','S34','S34a','S35','S36','S30a','S33c','S36a','S36b','S32a','S32b','S36c'))
    for name in ('findings','cost','probes'):
        s=(PAPER/'generated'/(name+'.tex')).read_text()
        for line in s.splitlines():
            segment=re.sub(r'^\\paragraph\{.*?\} ','',line)
            if not segment:continue
            # Ignore discretionary hyphenation in two-column running text.
            expected=latex(segment).replace('-','')
            assert expected in flat(body).replace('-',''),(name,expected)
    for expected in ('+18.71','+22.66','13.23 to 1.71','9.28%','6.96%','0.0696','0.0775'):
        assert flat(expected) in flat(body) and flat(expected.rstrip('%')) in flat(''.join(extra)),expected
    print('Verified PDF table rows',sum(count.values()),count,'and all linked main-text blocks')
    return count


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    verify()
