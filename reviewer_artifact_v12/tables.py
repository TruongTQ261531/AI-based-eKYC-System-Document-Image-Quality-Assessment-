"""Regenerate the numerical S24–S26 companion figures and tables."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
out = HERE/'tables'
s = json.loads((HERE/'results/doc_summary.json').read_bytes())
q = s['queue']
c = q['calls']
a = s['total']['ok']
relaxed = s['total']['fold']
live = json.loads((HERE/'results/live_check.json').read_bytes())
refresh = '--write' in sys.argv
if refresh:
    out.mkdir(exist_ok=True)


def save(name,text):
    path = out/('dx-'+name+'.tex')
    if refresh:
        path.write_bytes(text.encode())
    if path.read_bytes()!=text.encode():
        raise ValueError(name)


def num(x):
    return f'{x:g}'


def labels(t):
    return t.replace('ID_CARD','ID').replace('RP_CARD','RP').replace('PP_TD3','Passport').replace('_',' ')


def fmt(x):
    return f'\u0024{x:+.1f}\u0024'


def chart():
    rows = list(s['by_template'].items())
    maxsize = max(r['ok'][k] for _,r in rows for k in ('regressions','fixes'))
    scale = 3.9/max(1,maxsize)
    txt = r'''\begin{center}
\begin{tikzpicture}[x=1cm,y=.46cm,font=\small\sffamily]
\definecolor{loss}{HTML}{954621}
\definecolor{gain}{HTML}{126260}
\fill[black!7] (-8.8,.5) rectangle (10.1,1.48);
\foreach \x/\label in {-3.4/Regressions,3.4/Recoveries,5.85/v5,7/v6,8.2/Net pp,9.55/Omit pp}
{\node[font=\small\sffamily\bfseries] at (\x,1) {\label};}
\node[anchor=west,font=\small\sffamily\bfseries] at (-8.7,1) {Layout (200 per row)};
'''
    for i,(name,r) in enumerate(rows):
        y=-i
        v=r['ok']
        if i%2:
            txt+=fr'\fill[black!3] (-8.8,{y-.5}) rectangle (10.1,{y+.5});'+'\n'
        txt+=fr'\node[anchor=west] at (-8.7,{y}) {{{labels(name)}}};'+'\n'
        for sign,k,col,anchor in [(-1,'regressions','loss','east'),(1,'fixes','gain','west')]:
            count=v[k]
            x=sign*scale*count
            txt+=fr'\fill[{col}] (0,{y-.26}) rectangle ({x:.4f},{y+.26});'+'\n'
            txt+=fr'\node[anchor={anchor}] at ({x:.4f},{y}) {{{count}}};'+'\n'
        for x,value in [(5.85,v['old']),(7,v['new']),(8.2,fmt(v['delta_pp'])),(9.55,fmt(r['without']))]:
            txt+=fr'\node at ({x},{y}) {{{value}}};'+'\n'
    return txt+r'''\draw[black!55] (0,.5)--(0,-8.5);
\end{tikzpicture}
\end{center}
\noindent Bars show directional counts on a common scale. The v5 and v6 columns count correct readings. Net pp gives the within-layout difference. Omit pp gives the difference on the 1,600 other fronts after that layout is removed. ID denotes identity card and RP denotes residence permit.
'''


from analyze import ratios
unique = set(json.loads((HERE/'results/exposure.json').read_bytes())['test']['test_only_scene_hashes'])
rows = json.loads((HERE/'results/doc_scores.json').read_bytes())
fresh = [r for r in rows if r['scene'] in unique]
assert len({r['scene'] for r in fresh})==len(unique)==96
check = ratios([r['primary']['ok'] for r in fresh])
lo,hi=s['range_without_one']
save('layouts',chart()+fr'''
\par\noindent Overall, v5 read {a['old']} and v6 read {a['new']} of 1,800 correctly. We observed {a['fixes']} recoveries and {a['regressions']} regressions, a net change of {fmt(a['delta_pp'])}\,pp. The nine deletion estimates range from {fmt(lo)} to {fmt(hi)}\,pp. We retained {s['outside']} out-of-frame fields using white fill. Among the {s['inside']['ok']['n']} fully in-frame fields the change was {fmt(s['inside']['ok']['delta_pp'])}\,pp. Ignoring case and whitespace produced {relaxed['regressions']} regressions and {relaxed['fixes']} recoveries. These checks are descriptive.
\par\noindent\textbf{{Scene reuse check.}} After inspecting the split metadata we added an exploratory check on the {check['n']} fronts from 96 scene keys absent from both other splits. There were {check['fixes']} recoveries and {check['regressions']} regressions. All 1,800 fronts remain in the primary comparison. Scene keys do not identify independent physical documents.
''')
t = r'''\begin{center}
\begin{tabular}{@{}lrrr@{}}\toprule
Certainty signal & Incumbent & Candidate risk & Joint product\\\midrule
'''
for key,name in [('conf','Native confidence'),('minimum','Minimum posterior'),('entropy','Mean entropy'),('margin','Mean margin'),('gini','Mean Gini'),('t2','Anchored T2'),('t4','Anchored T4')]:
    t+=' & '.join([name,*map(num,q['hits'][key])])+r'\\'+'\n'
t+=r'''\bottomrule\end{tabular}
\end{center}
'''
t+=fr'''\noindent The {q['n']} disagreements include {q['regressions']} regressions. We inspect {q['reviews']} fields. Random review would find {q['uniform_hits']:.2f} regressions in expectation. Relative to incumbent confidence, joint T4 changes recall by {fmt(q['delta_recall_pp']['A1'])}\,pp. Its difference from incumbent T4 is {fmt(q['delta_recall_pp']['A3'])}\,pp.
'''
t+=r'''\par\noindent\textbf{Paired controls.} Within each layout we took the first 40 hashed keys. Both v5 and v6 used identical pixels per arm. The detector searched a field patch extended by one field height on all sides. We selected the highest-overlap box at IoU at least 0.25 and padded each side by 8\% of its corresponding dimension. This control uses location information. The v3 and v4 comparison shares a decoder alphabet and similar file sizes (S21).

\begin{center}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Arm & Fields & Old correct & New correct & Regressions & Recoveries\\\midrule
'''
for name,panel in [(r'14\% padding',s['controls']['primary']),(r'8\% padding',s['controls']['narrow']),
                   ('Original on detector support',s['detector']['original']),('Detector',s['detector']['arm']),
                   (r'v3 to v4 at 14\%',s['controls']['other'])]:
    t+=' & '.join([name,*[str(panel['ok'][k]) for k in ['n','old','new','regressions','fixes']]])+r'\\'+'\n'
t+=r'''\bottomrule\end{tabular}
\end{center}
'''
x,y=s['detector']['flips']
t+=fr'''\noindent Detection missed {s['controls']['missing']}/360. Among matches, replacing the annotated crop with the detector crop repaired {x['fixes']} and broke {x['regressions']} v5 readings. For v6 the corresponding counts were {y['fixes']} and {y['regressions']}. The layout and field are fixed within these comparisons. These counts cannot explain historical errors on MIDV.
'''
save('ranks',t)
t = r'''\begin{center}
\begin{tabular}{@{}lrrr@{}}\toprule
Schedule & Extra v5 calls & Extra v6 calls & Total\\\midrule
'''
for k,name in [('full','Exhaustive T4'),('lazy','Incumbent first'),('progressive','Progressive replay')]:
    t+=' & '.join([name,*map(str,c[k]),str(sum(c[k]))])+r'\\'+'\n'
engine = json.loads((Path(__file__).parent/'results/live_all.json').read_bytes())['progressive_extra_calls']
t+=' & '.join(['Progressive online',*map(str,engine),str(sum(engine))])+r'\\'+'\n'
t+=r'''\bottomrule\end{tabular}
\end{center}
'''
t+=fr'''\noindent At {q['reviews']} reviews the progressive trace replay saved {c['calls_saved']} of {sum(c['full'])} extra queries ({c['saved_pct']:.1f}\%) relative to exhaustive T4. The online run saved {sum(c['full'])-sum(engine)} ({100*(1-sum(engine)/sum(c['full'])):.1f}\%). The selected weights were identical for all {q['n']} disagreements, including boundary ties. On the {len(live['units'])}-item live fixture the same check passed with {sum(live['progressive_extra_calls'])} versus {sum(live['full_extra_calls'])} extra calls. Each count excludes base readings. Difference in call count does not determine elapsed time, especially when the readers have unequal costs.
'''
save('cost',t)
