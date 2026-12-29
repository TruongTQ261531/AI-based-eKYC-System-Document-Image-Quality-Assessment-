"""Separate same-family updates from large cross-engine losses before aggregation."""
import json
from zipfile import ZipFile
from stats13 import BASE,HERE,read

def panels():
    src='reviewer_artifact_v11/data/confirmatory_novelty_aggregate.json'
    if (BASE/'historical.zip').exists():
        with ZipFile(BASE/'historical.zip') as z: d=json.loads(z.read(src))
    else:
        d=read(HERE.parent/src)
    pp={'rapid_v4','rapid_v5','pp_v6'}
    for i,name in enumerate(['M519-REUSE','M519-TEST','M20-SHARED','M20-ALL1644']):
        a=d[('m519_prosp','m519','m20','m20')[i]]
        pairs=a['h3_transfer_and_circuit_breaker'+('_all_1644' if i==3 else '')]['alpha_0.05']['pairs']
        groups={'PP upgrades':[],'Large losses':[],'Other cross-engine':[]}
        for x in pairs:
            label='PP upgrades' if {x['src'],x['tgt']}<=pp else 'Large losses' if x['src'] in pp else 'Other cross-engine'
            assert bool(x['cb_halted'])==(label=='Large losses')
            groups[label].append(x)
        assert list(map(len,groups.values()))==[3,4,3]
        for label,rows in groups.items():
            for rule,key in [('Raw','raw_transfer'),('Guarded','guarded_uaha')]:
                row=[name,label,len(rows),rule]
                for method in ['native_conf','na_codh_t4_bin']:
                    stats=[r['methods'][method][key] for r in rows]
                    v=[max(0,x['risk']-.05)*100 for x in stats if x['accepted']]
                    row.extend([len(stats)-len(v),'%.2f'%(100*sum(x['cov'] for x in stats)/len(stats)),
                                '%.2f'%max(v) if v else '---'])
                yield row


def main_table():
    rows=[]
    for panel,label,n,rule,*data in panels():
        if label!='PP upgrades':continue
        rows.append(' & '.join(map(str,[panel if rule=='Raw' else '',rule,*data]))+r' \\')
    return r"""\begin{table*}[t]
\caption{Cutoff transfer at 5\% target risk for three PP-OCR upgrades per population. Mean coverage includes empty selections. Excess is the largest risk overrun among nonempty selections. S33b reports cross-engine substitutions separately.}
\label{tab:transfer}
\centering\small
\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llrrrrrr@{}}
\toprule
 & & \multicolumn{3}{c}{Native confidence} & \multicolumn{3}{c}{Optical headroom (T4)} \\
\cmidrule(lr){3-5}\cmidrule(lr){6-8}
Population & Rule & Empty / 3 & Mean cov. (\%) & Excess (pp) & Empty / 3 & Mean cov. (\%) & Excess (pp) \\
\midrule
"""+'\n\\addlinespace\n'.join('\n'.join(rows[i:i+2]) for i in range(0,8,2))+r"""
\bottomrule
\end{tabular*}
\par\smallskip
{\raggedright\footnotesize\noindent\textit{Note.} Guarded aligns scores and applies the T4 stop. H5 gives the historical average over ten directions.\par}
\end{table*}
"""
