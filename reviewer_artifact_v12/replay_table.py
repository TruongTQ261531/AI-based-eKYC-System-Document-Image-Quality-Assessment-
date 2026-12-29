"""Generate the S28 studio comparison, including the vector AUROC plot."""
from pathlib import Path
import json
import sys
from audit_crop import OUT, SUMMARY, validate

TARGET = OUT.parent.parent/'tables/dx-replay.tex'


def render():
    data = validate()
    panels = data['geometry']['comparison']
    historical = json.loads(SUMMARY.read_bytes())
    rows = [r'''\begin{center}
\begin{tabular}{@{}llrrrrrrrrc@{}}
\toprule
& & \multicolumn{2}{c}{Errors} & \multicolumn{2}{c}{Changes} & & \multicolumn{3}{c}{v6 AUROC} & \\
\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(lr){8-10}
Panel & Source & v5 & v6 & Breaks & Repairs & Queue & Conf. & T4 & Gap (pp) & T4 to confidence\\\midrule''']
    for name,group in [('shared_v6_box','Shared'),('all','All')]:
        archive = historical[name]['archive']
        for rule,label in [('archive','Archive'),('strict','Replay'),('fold','Replay, folded')]:
            run = archive if rule=='archive' else panels[name][rule]
            old,new = run['old']['errors'],run['new']['errors']
            breaks = archive['transitions']['CE'] if rule=='archive' else run['regressions']
            cf = run['new']['auc']['conf']
            t4 = run['new']['auc']['t4']
            bar = (r'\begin{tikzpicture}[x=1cm,y=1cm,baseline=-.55ex]'
                   r'\draw[black!20] (0,0)--(4.5,0);'
                   r'\foreach \x in {0,1.5,3,4.5}{\draw[black!40] (\x,-.055)--(\x,.055);}'
                   fr'\draw[black!60,line width=1pt] ({10*t4-5.5:.5f},0)--({10*cf-5.5:.5f},0);'
                   fr'\fill[orange!75!black] ({10*t4-5.5:.5f},0) circle (2.2pt);'
                   fr'\fill[teal!75!black] ({10*cf-5.5:.5f},0) ++(-.07,-.07) rectangle ++(.14,.14);'
                   r'\end{tikzpicture}')
            rows.append(' & '.join([group,label,str(old),str(new),str(breaks),str(old-new+breaks),
                str(run['disagreements']),f'{cf:.5f}',f'{t4:.5f}',f'\u0024{100*(t4-cf):.2f}\u0024',bar])+r'\\')
        if group=='Shared':
            rows.append(r'\midrule')
    rows.append(r'''\bottomrule
\end{tabular}
\end{center}
\noindent Circles show T4 and squares native confidence. Ticks mark 0.55, 0.70, 0.85 and 1.00. The gap is T4 minus confidence in AUROC points. Breaks are correct-to-error transitions and repairs error-to-correct. The disagreement queue also includes changed wrong readings. Folded scoring uppercases both readings and references after role normalization.

\begin{center}
\begin{tabular}{@{}llrrrrrrrrrr@{}}\toprule
& & & & \multicolumn{7}{c}{Incumbent certainty} & Joint\\
\cmidrule(lr){5-11}
Replay panel & Scoring & Inspected & Breaks & Conf. & Minimum & Entropy & Gini & Margin & T2 & T4 & T4\\\midrule''')
    for name,group in [('shared_v6_box','Shared'),('all','All')]:
        for rule,label in [('strict','Strict'),('fold','Folded')]:
            run = panels[name][rule]
            hits = run['hits']
            cols = [hits[k][0] for k in ('conf','minimum','entropy','gini','margin','t2','t4')]
            rows.append(' & '.join([group,label,str(run['reviews']),str(run['regressions']),
                *[f'{x:g}' for x in cols],f"{hits['t4'][2]:g}"])+r'\\')
    rows.append(r'''\bottomrule
\end{tabular}
\end{center}
\noindent Entries after Breaks are expected retrieved breaks at 20\% of each queue rounded to the nearest integer, averaging ties. Certainty favors low entropy and low token Gini. The last column uses incumbent T4 times one minus candidate T4. The receipt retains all candidate-risk and product comparisons. These small descriptive comparisons have no new significance tests.''')
    return '\n'.join(rows)+'\n'


if __name__=='__main__':
    value = render()
    if '--write' in sys.argv:
        TARGET.write_text(value,encoding='utf8')
    if value!=TARGET.read_text(encoding='utf8'):
        raise ValueError('Regenerate the S28 comparison')
