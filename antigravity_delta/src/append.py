"""Resolve references against the just-built two-column paper and append the new supplement."""
from paths import *
import re
def extend(d):
    aux=(d/'Ekyc.aux').read_text()
    refs=dict(re.findall(r'\\bibcite\{([^}]+)\}\{\{(\d+)\}',aux))
    assert len(refs)>=42
    sp=d/'supplementary/supplementary_results_ekyc.tex'
    txt=sp.read_text().replace('Table 4, Secs.', 'Tables 4--5, Secs.')
    a=d/'delta'
    def part(k):
        return (a/(k+'.tex')).read_text()
    def cite(m):return '~['+', '.join(refs[x] for x in m[1].split(','))+']'
    def here(v):
        return v.replace('[t]','[h!]').replace(r'\begin{table*}',r'\begin{table}').replace(r'\end{table*}',r'\end{table}').replace(r'\begin{figure*}',r'\begin{figure}').replace(r'\end{figure*}',r'\end{figure}')
    new=''.join(part(k) for k in ['inventory','matched','builds','durations'] if (a/(k+'.tex')).exists())
    new+=r'\clearpage\section*{A5. Separating clipping from layout exclusion}'+'\n'+here(part('clip')+part('curves'))+part('curvenotes')
    new+=r'\clearpage\section*{A6. Which failure does the control test?}'+'\n'+here(re.sub(r'~\\cite\{([^}]+)\}',cite,part('mechanisms')))
    new+=r"""\noindent Citations refer to the main paper. The field-selection comparison is available in \texttt{controls.csv}. Its AUROC and AURC summaries cannot be inverted to obtain review hits on individual disagreements. A blank cell means the underlying ranking or the run is unavailable."""
    txt=txt.replace(r'\end{document}',new+'\n'+r'\end{document}')
    sp.write_text(txt)
if __name__=='__main__':extend(Path(sys.argv[1]))
