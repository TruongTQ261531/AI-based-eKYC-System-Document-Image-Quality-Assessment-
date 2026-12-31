"""Build slots A--D plus full decomposition and vector review curves from replayed evidence."""
from paths import *
from queues import METHODS,COST,REGIMES,NAMES,READERS,PANELS
from collections import Counter
import csv,re
T=AG/'tables'
def write(name,txt):
    (T/(name+'.tex')).write_text(txt.strip()+'\n')
def row(xs):return ' & '.join(str(x) for x in xs)+r' \\'
def table(cap,lab,fmt,head,body,wide=False,note=''):
    env='table*' if wide else 'table'
    return '\n'.join([r'\begin{'+env+r'}[t]',r'\caption{'+cap+r'}\label{'+lab+'}',r'\centering\footnotesize\setlength{\tabcolsep}{3pt}',
        r'\begin{tabular*}{'+(r'\textwidth' if wide else r'\columnwidth')+r'}{@{\extracolsep{\fill}}'+fmt+r'@{}}\toprule',
        head+r'\midrule',*body,r'\bottomrule\end{tabular*}',r'\par\smallskip\raggedright '+note if note else '',r'\end{'+env+'}'])
def build():
    archive=read(OUT/'archive.json')
    paper=ROOT/('paper' if (ROOT/'paper').is_dir() else 'manuscript_v13')
    h1=(paper/'supplementary/supplementary_results_ekyc.tex').read_text()
    cc,ce,ec,ee,n=map(int,re.search(r'Field & (\d+) & (\d+) & (\d+) & (\d+) & (\d+)',h1.replace(',','')).groups())
    assert cc+ce+ec+ee==n==1944
    def fmt(a,b):return '%.1f'%(100*a/b)
    cells=[['M20-CAP',n,360,'--',fmt(cc+ce,n),'--',fmt(cc+ec,n),'--','--']]
    for name,g in zip(PANELS,[33,33,319,328]):
        s=archive['accuracy'][name]
        cells.append([name,s[0][1],g,*[fmt(*c) for c in s[:2]],'--',*[fmt(*c) for c in s[2:]]])
    extra=read(OUT/'impact.json') if (OUT/'impact.json').exists() else {}
    for split in ['valid','test']:
        src=read(V/(split+'.json'))
        eng=[fmt(sum(z['r'][i]['ok'] for z in src),len(src)) for i in range(4)]
        ascii=extra.get('Doc',{}).get('ascii')
        eng+=[fmt(z,1800) for z in ascii['correct'][-2:]] if split=='test' and ascii and ascii['n']==1800 else ['--','--']
        cells.append(['DocXPand '+split,len(src),9,*eng])
    write('A',table(r'Normalized exact field match (\%). Groups are IDs for MIDV-2020, templates for M519 and layouts for DocXPand. S and M denote v6 Small and Medium. Dashes indicate untested cells.','tab:suites','lrrrrrrrr',
       row(['Population','Fields','Groups','v4','v5','S','M','EasyOCR','Tesseract']),[row(c) for c in cells],True))
    doc=read(B/'results/doc_scores.json')
    assert set(Counter(r['template'] for r in doc).values())=={200}
    assert set(r['template']for r in doc)=={'PP_TD3_'+k for k in 'ABC'}|{'RP_CARD_TD'+i for i in '12'}|{'ID_CARD_TD'+i+'_'+k for i in '12' for k in 'AB'}
    assert sum(r['outside'] for r in doc)==64
    groups=read(AG/'local/confirmatory_lock.json')['enrollment']['ids_by_type']
    assert set(groups.values())=={36} and sorted(groups)==sorted('alb_id aze_passport esp_id est_id fin_id grc_passport lva_passport rus_internalpassport srb_passport svk_id'.split())
    write('C',r"""\paragraph{Composition.}
Each MIDV-2020 type contributes 36 IDs with a photo and a scan per ID. The cards cover Albania, Estonia, Finland, Slovakia and Spain (Latin). Passports cover Azerbaijan, Latvia and Serbia, Greece (Greek and Latin), and Russia (internal, Cyrillic). These are document scripts. The scored roles are numbers and dates. Retained document corners passed a one-pixel tolerance. Runtime field clipping was not logged. DocXPand contributes 200 front identifiers per layout (ID TD1 A/B, ID TD2 A/B, RP TD1/2, PP TD3 A/B/C). Only ID TD2 B has boxes outside the frame (64/200).""")
    write('B',r"""\paragraph{Common validation.}
On grayscale input downscaled to at most 960 pixels on its long side, let $b,p,s,v$ be mean, 90th percentile, standard deviation and Laplacian variance. Reject a short original side below 160, $s<3$, or $b<25$ with $p<60$. At top-class probability $\geq0.8$, also reject Dark with $b<55,p<110$ or Blur with $v<75$ (MobileNetV3~\cite{howard2019}). The identifier must fully match \texttt{[A-Za-z0-9-]+}. After trimming whitespace, returned dates must be valid calendar dates in \texttt{YYYY-MM-DD} form. Missing or abstained dates bypass schema checking. The separate presence rule requires every applicable role.""")
    rows=read(OUT/'queues.json')
    by={(r['pair'],r['mask'],r['method']):r for r in rows}
    def triple(x):
        return ('%.1f'%x['hits']).removesuffix('.0')+' / %.1f / %.3f'%(100*x['r20'],x['ap'])
    hdr=[str(by[p,'full','conf']['k'])+' reviews' for p in NAMES]
    write('D',table(r'DocXPand changes. Expected hits / recall (\%) / AP at uniform tie order. Review slots use 20\% of each queue. AP uses the entire queue. Calls are extra OCR reads per change, at most.','ag:triage','lcrrr',
        row(['Ranking','Calls',r'v4 to v5 (84 events)',r'v5 to S (21 events)',r'v5 to M (49 events)'])+row(['','',*hdr]),
        [row([METHODS[k],COST[k],*[triple(by[p,'full',k]) for p in NAMES]]) for k in METHODS],True))
    write('clip',table(r'Joint T4 after changing the evaluated population. The queue is rebuilt for each subset. APFD weights all events equally. AURC measures risk among the remaining unreviewed changes.','ag:clip','llrrrrrrr',
        row(['Swap','Subset','Changes','Events','Slots','Hits','AP','APFD','AURC']),
        [row([p,m,r['n'],r['events'],r['k'],'%.1f'%r['hits'],*['%.4f'%r[k] for k in ('ap','apfd','aurc')]]) for p in NAMES for m in REGIMES for r in [by[p,m,'joint_t4']]],True))
    ls=list(csv.DictReader((OUT/'transfer.csv').open()))
    data=[]
    for n in PANELS:
        for arm in ['raw_transfer','guarded_uaha']:
            v=[]
            for s in ['native_conf','na_codh_t4_bin']:
                cells=[x for x in ls if x['population']==n and x['arm']==arm and x['signal']==s]
                assert [(c['source'],c['target']) for c in cells]==[(READERS[a],READERS[b]) for a,b in [(0,1),(1,2),(0,2)]]
                cov=[100*float(x['coverage']) for x in cells]
                v.extend(['%.1f/'%c+('%.2f'%(100*float(x['risk'])) if x['risk'] else '--') for x,c in zip(cells,cov)])
                v.append('%.1f--%.1f'%(min(cov),max(cov)))
            data.append(row([n if arm=='raw_transfer' else '', 'Raw' if arm=='raw_transfer' else 'Guard',*v]))
    write('transfer',table(r'Coverage / risk (\%) at the 5\% target. Range gives minimum and maximum coverage across three upgrades. A dash means undefined risk.','tab:transfer','llrrrrrrrr',row(['','',r'\multicolumn{4}{c}{Confidence}',r'\multicolumn{4}{c}{T4}'])+row(['Population','Rule']+['4 to 5','5 to M','4 to M','Range']*2),data,True))
    write('latency',table('Batch seconds per M519-REUSE field. Ratios use unrounded totals for all 750 fields.','tab:latency','lrrr',row(['Reader','Base','T4 total','Ratio']),
        [row([name,'%.5f'%x,'%.5f'%y,r'%.3f$\times$'%z]) for key,name in zip(READERS,['v4','v5','Medium','EasyOCR','Tesseract']) for x,y,z in [archive['latency'][key]]]))
    plot()
def plot():
    values=list(csv.DictReader((OUT/'recall.csv').open()))
    tex=[r'\begin{figure*}[t]\centering']
    for pair in NAMES:
        tex+=[r'\begin{tikzpicture}[x=4.1cm,y=2.6cm,font=\scriptsize]',r'\draw[->] (0,0)--(1.04,0); \draw[->] (0,0)--(0,1.05);',
            r'\node[above] at (.5,1.06){'+{'45':'v4 to v5','5M':'v5 to Medium','5S':'v5 to Small'}[pair]+'};']
        for i in (20,40,60,80,100):
            tex.append(r'\draw[black!20](0,%s)--(1,%s);\node[left] at (0,%s){%s};'%(i/100,i/100,i/100,i))
        for i in range(10,51,10):tex.append(r'\node[below] at (%s,0){%s};'%(i/50,i))
        for mask,style in zip(REGIMES,['black','blue!70!black,dashed','red!70!black,dotted']):
            coords=' '.join('(%.3f,%.5f)'%(int(r['budget'])/50,float(r['recall'])) for r in values if r['method']=='joint_t4' and r['budget']!='absolute' and r['pair']==pair and r['mask']==mask)
            tex.append(r'\draw[thick,'+style+'] plot coordinates {'+coords+'};')
        tex.append(r'\end{tikzpicture}\hfill')
    write('curves','\n'.join(tex+[r'\caption{Joint T4 recall (vertical, \%) across review budgets (horizontal, \%). Solid includes all fields, dashed removes 64 clipped boxes and dotted omits their layout.}\end{figure*}']))
if __name__=='__main__':build()
