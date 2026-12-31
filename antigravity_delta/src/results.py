"""All narrative values here are rendered from the same machine-readable reviews."""
from paths import *
from delta_tables import table,row,write
def texnum(x):
    z='%.3g'%x
    if 'e' not in z:return z
    a,b=z.split('e')
    return r'$%s\times 10^{%d}$'%(a,int(b))
def sec(name,body):
    return '\\clearpage\n\\section*{'+name+'}\n'+body+'\n'
def simple(title,head,content,note=''):
    head=head.split('|')
    assert all(len(r)==len(head) for r in content),title
    return '\n'.join([r'\par\medskip\noindent\textbf{'+title+r'}\par\smallskip\begin{center}\small\setlength{\tabcolsep}{3.5pt}\begin{tabular}{@{}l'+'r'*(len(head)-1)+r'@{}}\toprule',row(head)+r'\midrule',*map(row,content),r'\bottomrule\end{tabular}\end{center}',r'\noindent '+note+r'\par'])
def addendum():
    m=read(OUT/'models.json')
    models=['4','5','Tiny','S','M','RapidM','Easy','Tess']
    names=['v4','Latin v5','Tiny','Small','Medium','Registry Medium','EasyOCR','Tesseract']
    text=simple('Recognition packages','Reader|Language or pack|File bytes|Stored elements|Outputs|SHA-256 prefix',
       [[name,d['package'],f"{d['bytes']:,}",f"{d['parameters']:,}",f"{d['classes']:,}",r'\texttt{'+d['sha256'][:16]+'}'] for k,name in zip(models,names) for d in [m[k]]],
       r"""For ONNX we count floating initializers and tensor constants including folded values, for EasyOCR float parameters, and for Tesseract serialized LSTM weights. Tesseract has 111 recoded outputs and 112 unicharset entries. Small and both Medium exports have the same ordered decoder inventory. The Tiny model has a different output space. The two Medium files are distinct builds. Their hashes alone cannot predict disagreement.""")
    a=read(OUT/'extension.json');p=read(OUT/'purge.json')
    text+=simple('New field populations after excluding validation scenes','Field|Supplied|No box|Crosses frame|Scored|v5 correct|Medium correct|Changes|Regressions|Event scenes',
       [[name,*[d[k] for k in ('annotated','malformed','outside','n','old','new','changes','regressions')],d['scene_events'][0]] for name in ['number','birth','expiry','MRZ','pooled'] for d in [a[name]]],
       r"""The classification and localization split supplies %(test)s test images. Removing %(excluded)s images leaves %(retained)s in %(distinct_scenes)s scenes, including %(added_files)s files outside the recognition test split. No retained scene or image hash intersects either validation set (%(validation_hashes)s distinct validation files). This excludes the 433 overlapping scenes identified among the recognition fronts. The birth-date exclusions are missing positions on ID TD1 B. Dates retain their printed format. For a multi-line MRZ we divide the annotated block into equal-height lines and require every line to match. A regression here is a normalized field match lost at upgrade. A field and a physical ID are different units."""%p)
    pl=[r for r in read(OUT/'planning.json') if r['arm']=='pooled']
    text+=r"""\paragraph{Resolution.} The """+str(a['pooled']['regressions'])+r""" regressions involve """+str(a['pooled']['layout_events'][0])+r""" layout sides. As a planning illustration, suppose each regression independently gives one method an exclusive hit with total probability $d$ and a difference of 0.10 in favor of the first. Averaging a two-sided exact sign test at 5\% over the binomial discordance count gives power of """+', '.join(r'%.1f\%%'%(100*r['power']) for r in pl)+r""" for $d=0.2,0.4,0.6$. This conditional calculation supplies no test of equivalence or inference to unseen templates."""
    write('expanded',r'''\paragraph{New scenes.} After excluding validation scenes from %s test images, %s remained. Across %s in-frame number, date and MRZ fields, v5 to Medium changed %s readings and lost %d correct ones. These synthetic scenes still share layouts (Appendix A1).'''%(f"{p['test']:,}",f"{p['retained']:,}",f"{a['pooled']['n']:,}",f"{a['pooled']['changes']:,}",a['pooled']['regressions']))
    write('inventory',sec('A1. What the labels and builds hold fixed',text))
    write('curvenotes',r"""\noindent For each change, AP averages precision at regression positions. APFD is $1-\sum_i r_i/(NR)+1/(2N)$ with equal change costs, $N$ changes and $R$ regression ranks $r_i$. AURC averages the residual risk over the $N$ nonempty retained sizes after the highest priorities leave for review. We average uniformly over tied permutations. The filters change prevalence as well as the queue. The numeric release contains the corresponding trajectories for all eight rankings at every integer budget. Full keeps all 1,800 fields. Inside discards 64 boxes only. Eight removes all 200 fields from ID TD2 B.""")
    if (OUT/'impact.json').exists():impact()
    if (OUT/'timing.json').exists():timing()
def impact():
    res=read(OUT/'impact.json')
    doc,mid=res['Doc'],res['MIDV']
    text=simple('Same vocabulary, different capacity','Population|Fields|Small correct|Medium correct|Changes|Regressions|Fixes',
        [[name,*[r[k] for k in ('n','small','medium','changes','regressions','fixes')]] for name,sub in res.items() for r in [sub['matched']]],
        'These two readers have identical decoder entries. Training history and architecture remain uncontrolled. The passport windows include two views per test ID.')
    text+=simple('English-only controls on printable ASCII references','Population|Fields|v4|v5|Small|Medium|EasyOCR|Tesseract',
       [[name,x['ascii']['n'],*x['ascii']['correct']] for name,x in res.items()],'Counts are normalized exact matches on identical fields. These are additional identifier controls. They cannot reconstruct language-matched results on the original mixed-script mobile fields.')
    text+=simple('Sensitivity to large cross-engine losses','Corpus|Source|Target|Accuracy change (pp)|Mean confidence shift|Mean T4 shift|Confidence stop|T4 stop',
        [[name,r['old'],r['new'],'%+.2f'%(100*r['acc']),'%+.4f'%r['confidence'],'%+.4f'%r['t4'],'yes' if r['conf_stop'] else 'no','yes' if r['stop'] else 'no']for name,x in res.items()for r in x['ascii']['swaps']],
        r'Losses exceeding five percentage points define degradation. Each rule stops at a mean shift below $-0.02$. Directions share inputs. English Gen2 uses single-crop greedy reads and no low-contrast retries. Tesseract uses English line mode.')
    subsets=doc['sensitivity']
    k=subsets['full']['joint']['fixed_k']
    text+=simple('Small to Medium after changing the sample','Subset|Changes|Events|Slots|Hits C / J|AP C / J|Hits C / J at '+str(k),
        [[label,r['changes'],r['regressions'],c['k'],'%g / %g'%(c['hits'],j['hits']),'%.3f / %.3f'%(c['ap'],j['ap']),'%g / %g'%(c['fixed_hits'],j['fixed_hits'])] for name,label in [('full','Full'),('inside','Inside'),('omit_ID_CARD_TD2_B','Eight layouts')] for r in [subsets[name]] for c,j in [(r['conf'],r['joint'])]],
        r'Confidence (C) ranks by the incumbent score. Joint T4 (J) combines the incumbent and candidate. Slots use 20\%% of changes rounded to the nearest review. The last column fixes the full-sample budget. Inside drops 64 boxes. Eight layouts drops ID TD2 B. With one layout removed at a time, confidence found more regressions in %d/9 comparisons at the fixed budget. This is a post-hoc diagnostic with overlapping subsets.'%sum(v['conf']['fixed_hits']>v['joint']['fixed_hits'] for key,v in subsets.items() if key.startswith('omit_')))
    write('matched',sec('A2. Vocabulary and language controls',text))
    data=[]
    for name,x in res.items():
        for key in ['width','opencv','onnx']:
            for k,r in zip(dict(width=['v4','v5','Small','Medium'],opencv=['v4','v5','Medium'],onnx=['Medium'])[key],[x[key]] if key=='onnx' else x[key],strict=True):
                data.append([name,key,k,r['n'],r['raw'],r['reference'],r['correct_before'],r['correct_after'],texnum(r['confidence_max']),texnum(r['t4_mean']),r['stable_shift'],r['flips']])
    text=simple('Build and input interventions','Set|Change|Reader|N|Flips|Labels|A|B|Max $\\lvert\\Delta c\\rvert$|Mean $\\lvert\\Delta T4\\rvert$|Stable|Decisions',data,
        r"""A and B give correct counts on labeled fields. Flips count raw string changes. Stable counts unchanged raw strings with $|\Delta T4|>10^{-7}$. Decisions count field acceptances that switch at a frozen confidence cutoff. On DocXPand the largest validation coverage meeting 5\% risk and minimum support 12 sets the cutoff. On MIDV the 19th largest of 24 calibration confidences sets it. These are field diagnostics. The 48 artificial warps include calibration observations and three images without reference labels. Width and ONNX use 72 separate test windows. A to B is 320 to 480 minimum width, OpenCV 4.11 to 5.0, or Medium to registry Medium.""")
    text+=simple('Ordering on common disagreements','Corpus|Pair|Changes A|Changes B|Entered|Left|Common|Spearman|Slots|Turnover',
        [[name,pair,r['before'],r['after'],r['enter'],r['exit'],r['joined'],'--' if r['rho'] is None else '%.3f'%r['rho'],r['k'],'--' if not r['k'] else '%.3f'%r['turnover']]for name,x in res.items() for pair,r in zip(['4 to 5','5 to S','5 to M','S to M'],x['rankings'])],
        'Turnover is half the absolute change in joint T4 inclusion weights divided by the slot count. A dash indicates an empty budget or undefined correlation.')
    text+=simple('Inverse warps on identical decoded arrays','Corpus|Images|Pixel changes|Changed crops|Peak absolute shift|Channel mean|Total L1',
        [[name,r['n'],r['changed'],r['crop_changed'],r['peak'],'%.6g'%r['mean'],r['l1']]for name,x in res.items() for r in [x['pixels']]],
        'The passport diagnostic warps the page and then samples the identifier. The synthetic arm directly warps the annotated field. All downstream inference uses one pinned build.')
    write('builds',sec('A3. From pixels to review order',text))
    o=doc['onnx'];w=doc['width'][3];rr=doc['rankings'][2]
    a=doc['matched']
    assert rr['rho'] is not None
    write('outcomes',r"""On 1,800 DocXPand fields, swapping the Medium export (\texttt{9c09abf0} to \texttt{eef44482}) changed %d raw strings and %d field decisions at a fixed validation cutoff. Maximum confidence drift was %s. Changing the inverse warp from OpenCV 4.11 to 5.0 altered pixels in %d fields and changed %d Medium strings. On 48 artificial page warps the Medium string changed %d times. These are build diagnostics.
\paragraph{Minimum width.} Raising singleton padding from 320 to 480 changed %d Medium strings. A further %d unchanged strings shifted T4 by more than $10^{-7}$. Among %d changes common to both v5--Medium queues, joint T4 rank correlation was %.3f and %.1f\%% of review weight moved at 20\%%. The cutoff switched %d field decisions. In 72 passport windows, %d Medium scores moved with no string changes (Appendix A3)."""%(o['raw'],o['flips'],texnum(o['confidence_max']),doc['pixels']['changed'],doc['opencv'][2]['raw'],mid['opencv'][2]['raw'],w['raw'],w['stable_shift'],rr['joined'],rr['rho'],100*rr['turnover'],w['flips'],mid['width'][3]['stable_shift']))
    write('matchnote',r"""With the same decoder entries on DocXPand, Small to Medium lost %d of %d correct readings and fixed %d errors. In %d reviews, confidence caught %g losses and joint T4 caught %g. After excluding just the clipped boxes, the counts at the same budget were %g and %g. The swap lost %d correct readings on 72 passport windows. On printable ASCII identifiers, T4 stopped %d of %d degrading English substitutions across the two controls (Appendix A2)."""%(a['regressions'],a['small'],a['fixes'],a['conf']['k'],a['conf']['hits'],a['joint']['hits'],subsets['inside']['conf']['fixed_hits'],subsets['inside']['joint']['fixed_hits'],mid['matched']['regressions'],sum(r['stop'] and r['degradation'] for d in res.values() for r in d['ascii']['swaps']),sum(r['degradation'] for d in res.values() for r in d['ascii']['swaps'])))
def timing():
    data=read(OUT/'timing.json')
    sched=data['schedule']
    keys=['full','old','symmetric','cost']
    names=['Exhaustive','Incumbent-first','Symmetric','Cost-aware']
    def quant(z,digits):return ('%.*f [%.*f, %.*f]'%(digits,z['median'],digits,z['q1'],digits,z['q3']))
    body=simple('Paired policies at 101 review slots','Schedule|Elapsed seconds|CPU seconds|Weight matches|Call vectors',
       [[name,quant(x['wall'],1),quant(x['cpu'],1),f"{x['weight_matches']:,}",len(x['call_vectors'])] for name,k in zip(names,keys) for x in [sched[k]]],
       r"""Cells give medians [quartile 1, quartile 3] across ten fresh process blocks. Each policy starts with cached base readings on 503 changes. Call vectors count distinct pairs of v5 and Medium call totals. The raw log includes both counts and all 503 review weights for each run.""")
    body+=simple('Seconds per field, including the base read','Reader|Depth|Calls on 36 fields|Elapsed|Process CPU',
        [[k,s,v['calls'],quant(v['wall'],4),quant(v['cpu'],4)] for k in ['v4','v5','Medium','Easy','Tess'] for s in ['base','T2','T4']for v in [data['seconds_per_field'][k][s]]],
        r"""Four hash-ordered fields per layout. All lanes use a single pinned logical CPU with one thread and eight warm-up reads. The host reports AMD EPYC 9V74, Debian 13, a four-CPU quota and 32 GiB of memory. Physical exclusivity is unknown. The v5 and Medium measurements share ten policy permutations. Additional readers use separate processes. These times cannot be paired with the 750 mobile timings.""")
    write('durations',sec('A4. Timing distributions',body))
    write('decisioncost',r'''Stopping early reduces work only when it avoids expensive reads. Over ten blocks the median process CPU times for incumbent-first, symmetric and cost-aware schedules were %s seconds. The policy comparison is conditional on this CPU, queue and review budget.'''%(', '.join('%.1f'%sched[k]['cpu']['median'] for k in keys[1:])))
    write('times',r"""\paragraph{Time at fixed yield.} On 503 changes, exhaustive, incumbent-first, symmetric and cost-aware schedules took median elapsed times of %s seconds over ten randomized blocks on one pinned CPU. Every run matched all review weights. Appendix A4 reports CPU times and quartiles."""%(', '.join('%.1f'%sched[k]['wall']['median'] for k in keys)))
if __name__=='__main__':addendum()
