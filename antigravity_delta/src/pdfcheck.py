"""Check the actual merged files, including reference placement and supplement rendering."""
from paths import *
import subprocess,re,unicodedata,pymupdf
def check(folder):
    sources=(folder/'Ekyc.tex').read_text()
    assert sources.startswith(r'\documentclass[sigconf,review,anonymous]{acmart}')
    assert r'\acmConference[EASE 2027]{The 31st International Conference on Evaluation and Assessment in Software Engineering}{15--18 June, 2027}{Hanoi, Vietnam}' in sources
    results={}
    for part in ['Ekyc','supplementary/supplementary_results_ekyc']:
        stem=folder/part
        log=stem.with_suffix('.log').read_text(errors='replace')
        assert 'undefined references' not in log and 'undefined citations' not in log
        assert not re.search(r'(Reference|Citation).*undefined|multiply defined',log,re.I)
        boxes=re.findall(r'Overfull \\[hv]box \(([0-9.]+)pt',log)
        assert not any(float(b)>2. for b in boxes),boxes
        pdf=stem.with_suffix('.pdf')
        inf=subprocess.check_output(['pdfinfo',pdf],text=True)
        assert not re.search(r'^(Author|Creator|Producer):[ \t]*\S',inf,re.M)
        raw=subprocess.check_output(['pdftotext','-layout',pdf,'-']).decode()
        assert '??' not in raw
        pages=raw.rstrip('\f').split('\f')
        with pymupdf.open(pdf) as d:
            assert len(pages)==len(d)
            assert all(not d.metadata[k] for k in ('author','creator','producer'))
            if part=='Ekyc':
                assert 11<=len(pages)<=12
                url='https://figshare.com/s/b390ba15b1eb5ce78a17'
                assert any(url==a.get('uri') for p in d for a in p.get_links())
                refs=[i+1 for i,s in enumerate(pages) if re.search(r'(?m)^\s*(?:\d+\s+)?References\b',s)]
                assert len(refs)==1 and 10<=refs[0]<=11 and len(pages)-refs[0]<2,refs
                assert any('Data and artifact availability' in t for t in pages[:10])
                results.update(reference_start=refs[0],references=(folder/'Ekyc.bbl').read_text().count(r'\bibitem'))
                assert results['references']==54
                assert 'Mean cov.' not in raw and 'Empty / 3' not in raw
                assert (folder/'delta/transfer.tex').read_bytes()==(AG/'tables/transfer.tex').read_bytes()
                assert 'Coverage / risk' in raw and 'New scenes.' in raw
                assert 'swapping the Medium export' in raw
                assert 'Table 5' in raw
                for name in ('Normalized exact field match','Common validation.','Composition.','Expected hits','Joint T2'):
                    assert name in unicodedata.normalize('NFKC',raw),name
            else:
                for s in (27,28,30,31,34,36):
                    assert re.search(r'\bS'+str(s)+r'\.',raw),s
                    assert '$'+str(s)+'.' not in raw
                for heading in ['Separating clipping','Vocabulary and language controls','From pixels to review order','Which failure does the control test']:
                    assert heading in raw,heading
                if (OUT/'timing.json').exists():
                    assert 'Timing distributions' in raw
                    for k,policy in read(OUT/'timing.json')['schedule'].items():
                        for met in ('wall','cpu'):
                            for q in ('q1','median','q3'):
                                n=f"{policy[met][q]:.1f}"
                                assert n in raw,(k,met,q,n)
                assert 'Inside' in raw and '48 / 35' in raw
        results[part]={'pages':len(pages),'largest_overflow_pt':max(map(float,boxes),default=0),'sha256':sha(pdf)}
    return results
if __name__=='__main__':print(json.dumps(check(Path(sys.argv[1])),indent=2))
