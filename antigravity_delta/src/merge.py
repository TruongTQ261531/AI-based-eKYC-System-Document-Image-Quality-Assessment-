"""Compose an isolated preview. Refuse to patch a changed base or write into a live source tree."""
from paths import *
import shutil
PAPER=ROOT/('paper' if (ROOT/'paper').is_dir() else 'manuscript_v13')
def stage(dest):
    src=PAPER/'Ekyc.tex'
    assert sha(src)=='90caa1aea8e93392acd2f157d04be2638e8d3cb831ed77f744db87dcc10df988'
    assert not dest.is_relative_to(ROOT.resolve()) and not dest.exists()
    dest.mkdir(parents=True)
    for p in PAPER.rglob('*'):
        if p.suffix not in ('.tex','.bib','.sty','.cls','.bst','.csv','.dat','.png','.jpg'):continue
        q=dest/p.relative_to(PAPER)
        q.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,q)
    shutil.copytree(AG/'tables',dest/'delta')
    lines=src.read_text().splitlines()
    def edit(i,new):lines[i-1]=new
    def slot(i,name):edit(i,r'\input{delta/'+name+'}')
    edit(147,r"""We test PP-OCRv4 Mobile (Chinese/English, 6,625 outputs), v5 Latin Mobile (504) and v6 Medium using RapidOCR~\cite{paddleocr,rapidocr,pp6report}. Small and Medium share all 18,710 ordered classes. English controls use EasyOCR Gen2~\cite{easyocr} and Tesseract 5.5.0~\cite{smith2007}. Table~\ref{tab:suites} separates the populations.""")
    edit(167,r'\input{delta/A}\input{delta/C}\input{delta/B}')
    edit(206,r"""Both guarded rules in Table~\ref{tab:transfer} stop if mean candidate minus incumbent T4 falls below $-0.02$. We also test a confidence-only stop. Degradation means an accuracy loss over 5\,pp.""")
    edit(210,r"""Our pixel filter marks a crop as flat if Laplacian variance is below 2.0 or grayscale contrast $(P_{95}-P_5)/\max(1,P_{95}+P_5)$ is below 0.05. We apply it before bisection or directly to confidence.""")
    edit(212,r'\paragraph{Alternative rankings.}')
    edit(213,r"""For synthetic identifiers, we rank by the old reader's margin, negative token Gini or negative entropy, by joint five-view geometric agreement~\cite{grc}, or by an eleven-feature logistic RiskBlend adaptation fitted on validation only~\cite{srinivasan2026riskblend}. We use five shifts or zooms per reader. The separate field-selection controls are in the supplement~\cite{li2018cgdiqa}.""")
    assert lines[292]==r'\input{generated/tab2_transfer.tex}'
    slot(293,'transfer')
    slot(355,'expanded')
    edit(314,r"""No PP upgrade triggered the stop. Both studio transfers from v4 selected nothing because no development cutoff met the risk and support requirements. The v5 cutoff of zero admitted everyone under raw transfer. The mean of these extremes describes no individual policy (Table~\ref{tab:transfer}).""")
    edit(348,r"""Table~\ref{ag:triage} compares all three queues. For v5 to Medium, joint T4 found one more regression than five-view agreement but four fewer than fitted fusion and six fewer than low entropy. The latter two required no additional reads. Only nine layouts contribute.""")
    slot(349,'D');slot(407,'latency')
    if (dest/'delta/outcomes.tex').exists():
        slot(379,'outcomes')
        for i in (381,382):edit(i,'')
    if (dest/'delta/times.tex').exists():
        edit(356,(dest/'generated/findings.tex').read_text().split(r'\paragraph{Time at fixed yield.}')[0]+r'\input{delta/times}')
    if (dest/'delta/work.tex').exists():
        edit(139,''.join([r'\input{delta/work}',lines[138]]))
        (dest/'references.bib').write_text((dest/'references.bib').read_text()+'\n'+(AG/'docs/verified.bib').read_text())
    if (dest/'delta/matchnote.tex').exists():
        edit(284,r'\input{delta/matchnote}')
    if (dest/'delta/decisioncost.tex').exists():
        slot(415,'decisioncost')
    edit(229,lines[228]+r' This extension used OpenAI Codex. Exact build identifiers were not logged. Tests enumerate tied orders and check cutoff, clipping, call-count and output invariants.')
    edit(389,lines[388]+r' Null invariance can also occur on a correct reading. Zeroing every invariant output creates a tie that can distort calibration. Appendix A6 compares the mechanisms.')
    edit(455,r"\clearpage")
    edit(456,lines[455].replace("page}=10","page}=11"))
    (dest/'Ekyc.tex').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':stage(Path(sys.argv[1]).resolve())
