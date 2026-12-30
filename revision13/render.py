"""Produce the new companion panels and linked paper paragraphs from checked summaries."""
from stats13 import *
from strata import panels,main_table

ROOT=HERE.parent
PAPER=ROOT/'manuscript_v13'
if not PAPER.exists(): PAPER=ROOT/'paper'
LABEL={'45':r'v4 $\to$ v5','5S':r'v5 $\to$ Small','5M':r'v5 $\to$ Medium'}
lines=[]
def emit(s):
    lines.append(s+'\n')
def page(title,lead):
    emit(r'\clearpage\section*{'+title+r'}\noindent '+lead)
def table(cols,head,rows):
    emit(r'\begin{center}\begin{tabular}{@{}'+cols+r'@{}}\toprule')
    emit(head+r'\\\midrule')
    for row in rows:
        assert len(row)==len(cols),(row,cols)
        emit(' & '.join(map(str,row))+r'\\')
    emit(r'\bottomrule\end{tabular}\end{center}')
def par(s):
    emit(r'\par\noindent '+s)
def f(x,n=2):
    return '---' if x is None else f'{x:.{n}f}'
def pct(x):
    return f(100*x,2) if x is not None else '---'
def pair(a):
    return ' / '.join(str(v) for v in a)

def decomposition(data):
    page('S30. How a single layout changes the review queue',
         r'Each field has one reference. $Q$ counts changed strings, $R$ newly wrong, $F$ newly correct and $D$ changed but wrong under both readers. Thus $Q=R+F+D$. Outside counts fields with any annotated corner outside the image. Medium is the v6 reader from S24.')
    rows=[]
    for key,r in list(data['v45'].items())[:9]:
        s=data['v56'][key]
        assert r['new']==s['old'] and r['outside']==s['outside']
        rows.append([key.replace('_CARD','').replace('_',' '),r['n'],r['outside'],r['old'],r['new'],s['new'],
                     *[pair([x[j] for j in ('q','events','fixes','double')]) for x in [r,s]]])
    table('lrrrrrll',r'Layout & Fields & Outside & Correct v4 & v5 & Medium & v4 to v5: $Q/R/F/D$ & v5 to Medium: $Q/R/F/D$',rows)
    gaps=data['v56']
    shift=[round(b-a,2) for a,b in zip(gaps['all']['delta'],gaps['eight']['delta'])]
    assert shift==[18.71,22.66] and all(data['v45'][q]['delta'][0]<0 for q in ('all','eight'))
    rows,jacks=[],[]
    for code,k in [('45','v45'),('5M','v56')]:
        for sample,title in [('all','9 layouts'),('eight','8 layouts'),('in_frame','In frame')]:
            s=data[k][sample]
            rows.append([LABEL[code],title,s['q'],s['events'],s['k'],f(s['random']),pair(map(int,s['hits'])),pair(map(f,s['lift']))])
            for j,r in enumerate(s.get('jack',[])):
                jacks.append([LABEL[code],title,['Confidence','Entropy'][j],f(r['estimate']),f(r['se']),
                              '$['+f(r['lo'])+', '+f(r['hi'])+']$',f(r['p'],3)])
    table('llrrrrll','Migration & Sample & $Q$ & $R$ & Reviews & Random hits & Hits J / C / E & Lift J / C / E',rows)
    par(r'J is joint T4, C incumbent confidence, E low incumbent token entropy. Lift divides hits by $kR/Q$ for $k$ uniformly chosen reviews. Eight layouts excludes ID TD2 B. In frame drops only the 64 flagged fields. Both rerank the retained queue at 20\%.')
    table('lllrrlr',r'Migration & Sample & J minus & Recall gap (pp) & SE & 95\% interval & Two-sided $p$',jacks)
    par(r'Delete each remaining layout and recompute the budget, ties and recall. With $G$ layouts the standard error is $\sqrt{(G-1)\sum_g(\Delta_{-g}-\bar\Delta)^2/G}$. Intervals and unadjusted tests use $t_{G-1}$ (8 or 7 df). These few, related designs support sensitivity checks only. ID TD2 B supplies 36.4\% of v4 to v5 changes, 61.3\% of changed double errors and 1.2\% of regressions. Removing only out-of-frame boxes leaves 91 reviews and a 14-hit confidence lead. The full layout effect also includes in-frame failures. For v5 to Medium the changes in the two gaps are $+18.71$ and $+22.66$\,pp. These compare two reranked queues with different denominators.')

def batching(d):
    page('S31. Distinguishing width padding from batch execution',
         r'For each reader, process the same crops three ways. A runs a singleton at its own width. B uses the normal batch of up to 32. C runs singletons with the maximum width that B would use for that set of active inputs. The minimum tensor width is 320 pixels at height 48. We recompute the null image, adaptive perturbations and gate in each arm. A change in a base reading can therefore also change its later probes.')
    rows=[]
    for s,name in [('doc','DocXPand'),('midv','MIDV')]:
        for reader,tag in [('5','v5'),('M','Medium')]:
            results=[d[s][reader][key] for key in ('batch','width','residual')]
            rows.append([name,tag,results[0]['n'],*[pair([v['strings'],v['changed']]) for v in results]])
    table('llrlll','Ordinary width & Reader & Fields & A vs B, strings / T4 & A vs C, strings / T4 & C vs B, strings / T4',rows)
    par(r'Strings counts different normalized base strings. T4 counts absolute differences above $10^{-7}$. Quantiles and bins below describe only A vs C differences above this threshold under forced padding. Edges are $10^{-7},0.01,0.05,0.10,0.25,0.50,1$ (left closed, final upper endpoint included). The two outcomes can overlap. C changes width without changing the number of images sent to the inference kernel. The contrasts need not add.')
    par(r'\textbf{Sampling.} Take 32 hash-ordered test fields per DocXPand layout. For the S21 MIDV control, use every fixed photo and scan window from 48 mock documents, including the development subset. Shuffle each panel with seed 1313 and retain blocks of 32. No transcription is needed. The DocXPand A vs B contrast was repeated independently and compared field by field.')
    par(r'\textbf{Did width actually change?} All 384 ordinary input tensors were 320 pixels wide in both modes. Thus matching the ordinary batch width makes no intervention. As a post-hoc check, repeat the first shuffled block per corpus with a forced minimum width of 480 in B and C. A remains 320. The recognizer adds padding without stretching the text. The contrast C vs B holds this wider canvas fixed.')
    forced=[]
    for s,name in [('wide_doc','DocXPand'),('wide_midv','MIDV')]:
        for k,model in [('5','v5'),('M','Medium')]:
            forced.append([name,model,32,*[pair([d[s][k][j]['strings'],d[s][k][j]['changed']]) for j in ['batch','width','residual']]])
    table('llrlll','Forced width & Reader & Fields & A vs B, string / T4 & A vs C, string / T4 & C vs B, string / T4',forced)
    rows=[]
    for s,name in [('wide_doc','DocXPand'),('wide_midv','MIDV')]:
        for k,model in [('5','v5'),('M','Medium')]:
            v=d[s][k]['width']
            rows.append([name,model,*[f(q,5) for q in v['quantiles']],pair(v['histogram'])])
    table('llrrrrl','Forced width, A vs C & Reader & Min & Median & P95 & Max & Bin counts',rows)
    par(r'\textbf{Historical limit.} S28 used different crops. The archived comparisons omit the 106 individual differences, original batches and allocation to fields. The new distributions quantify sensitivity under these controls. They cannot partition the S28 mismatches between batching, geometry and other changes. See \texttt{S31\_width.csv} for every paired contrast.')

def retrieval(out,depth,models,ranking):
    page('S32. Reader size and regression retrieval on the same 1,800 test fronts',
         r'The same field rectangles and exact-match labels apply to each pair. A smaller v6 conversion reduces the file-size difference from v5. Neither v6 model matches the v5 vocabulary. File bytes and decoder classes describe the executed binaries. They do not count trainable parameters. Full SHA-256 values appear in \texttt{revision13/models.json}.')
    table('lrrl','Reader & ONNX bytes & Classes & Digest prefix',[[x,v['bytes'],v['classes'],r'\texttt{'+v['sha256'][:16]+'}'] for x,v in zip(['v4','v5 Latin Mobile','v6 Small','v6 Medium'],models.values())])
    rows=[]
    for key,s in out.items():
        a=s['test']
        rows.append([LABEL[key],a['old'],a['new'],pct(a['old']/1800),pct(a['new']/1800),a['q'],a['events'],a['fixes'],a['double'],pair([round(a['q']*j/10) for j in (1,2,3)])])
    table('lrrrrrrrrl',r'Migration & Old correct & New correct & Old \% & New \% & Changed & Regressions & Repairs & Both wrong, changed & Budgets',rows)
    rows=[]
    for name,title in [('conf','Confidence'),('minimum','Minimum posterior'),('entropy','Low entropy'),('margin','Margin'),('gini','Low token Gini'),('joint_conf','Joint confidence'),('joint_entropy','Joint entropy'),('fusion','RiskBlend adaptation'),('t4','Incumbent T4'),('joint_geo','Joint geometry'),('incumbent_t2','Incumbent T2'),('joint_t2','Joint T2'),('joint_t4','Joint T4')]:
        row=[title]
        for k in LABEL:
            x=(depth['scores'][k][name.split('_')[0]] if name.endswith('_t2')
               else out[k]['test']['rules'][name])
            row+=[' / '.join(f(v*100,1) for v in x['recall']),f(x['ap'],4)]
        rows.append(row)
    table('llrlrlr','Score & v4 to v5 recall & AP & v5 to Small recall & AP & v5 to Medium recall & AP',rows)
    par(r'Recall at 10, 20 and 30\% gives tied boundary cases equal weight. AP averages over uniform permutations within each tie (H6, H13). Joint scores multiply incumbent reliability by one minus candidate reliability. For entropy and Gini use one minus the statistic. S34 documents the separate Small T2 run.')
    assert [v['flips'] for v in ranking.values()]==[[['t4','joint_geo']],[],[['joint_geo','joint_t4']]]
    par(r'\textbf{AP sensitivity.} Replacing precision at the end of each tie block by expected AP changed two orders in the previous comparisons. Joint geometry overtook incumbent T4 for v4 to v5 and joint T4 for v5 to Medium. No Small ordering changed. Budgeted hits were unaffected.')
    rows=[]
    for k,item in ranking.items():
        a=item['eight']
        rows.append([LABEL[k],a['q'],a['events'],a['budgets'][1],
                     *[f(a['rules'][name]['hits'][1],2) for name in ('conf','entropy','joint_t4','fusion','joint_geo')]])
    table('lrrrrrrrr',r'Without ID TD2 B & Changes & Regressions & Reviews & Confidence & Low entropy & Joint T4 & RiskBlend & Joint geometry',rows)
    par(r'\textbf{Hits at 20\%.} Freeze validation fits, omit one test layout and rerank (S30). For Small, joint T4 retrieves more regressions than confidence and low entropy but fewer than the fitted ranking. Geometry can give fractional hits. These are exploratory comparisons on eight familiar layouts.')

def calibration(out):
    page(r'S33. Calibration and selective admission at a 5\% target',
         r'Use 1,800 official validation fronts for fitting and 1,800 test fronts for reporting. There are no shared filenames, document keys or identifier values across these splits, but they share all layouts and 433 scenes. Validation and test are not independent samples of designs. We apply transfer to all fields, including agreements.')
    rows=[]
    for key,title in [('raw','Raw transfer'),('align','Agreed anchors'),('guard','Anchors plus T4 guard'),('temp','Temperature'),('step','Two temperatures'),('pooled','Pooled binomial'),('mondrian','Layout binomial'),('split_error','Error conformal'),('split_layout_error','Layout error conformal')]:
        row=[title]
        for k in ['5S','5M']:
            x=out[k]['calibration']['policies'][key]
            row.extend([x['n'],x['errors'],pct(x['coverage']),pct(x['risk']),f(x['deff'])])
        rows.append(row)
    table('lrrrrrrrrrr',r'Selector & Small $n$ & Errors & Cov. \% & Risk \% & DEFF & Medium $n$ & Errors & Cov. \% & Risk \% & DEFF',rows)
    for k in ['5S','5M']:
        c=out[k]['calibration']
        par(r'\textbf{'+LABEL[k]+r'.} Mean T4 change $'+f(c['mean_shift'],4)+r'$. Fitted temperatures (global, early, late) in reader order: '+', '.join('('+pair([a[0],*b])+')' for a,b in c['temps'].values())+'.')
    par(r'\textbf{Transfer.} For v5 take the largest whole-tie prefix with at least 12 cases and at most 5\% errors on validation. Apply its cutoff to the candidate. For the anchor control, match the fraction below the source cutoff by candidate quantile on nonempty agreeing test outputs without references. The T4 guard stops below a mean shift of $-0.02$. Temperature controls rescale each emitted posterior by $p^{1/T}$ and renormalize, then average maxima. Minimize validation field log loss separately by reader over $T\in\{0.5,0.75,1,1.25,1.5,2,3\}$, globally or separately for tokens 1--4 and the rest, and transfer the calibrated source cutoff.')
    par(r'\textbf{Separate risk targets.} Binomial selectors use candidate validation labels. Choose the first passing confidence threshold in 0.50 to 1.00 by 0.01 with at least 12 cases and a one-sided Clopper--Pearson upper bound at most 5\%. Bonferroni correct at 0.05 across 51 cutoffs, also across nine layouts for layout-specific decisions. The split conformal selectors admit if $(1+\#\{c_{\rm err}\ge c\})/(1+n_{\rm err})\le0.05$ among validation errors, pooled or within layout (Mondrian). This targets acceptance given error under exchangeability, distinct from error given acceptance. None guarantees test risk under clustering.')
    par(r'\textbf{Design effect.} For $n$ admissions at risk $p$, with $e_g$ errors among $n_g$ admissions, use $G\sum_g(e_g-pn_g)^2/[(G-1)np(1-p)]$ with $G=9$. Dashes indicate zero coverage or undefined variance. Large values flag concentrated errors. Nine layouts give noisy estimates.')

    expanded=read(HERE/'s33_extended.json')
    par(r'\textbf{Post-hoc grid sensitivity.} The original v5 early-token fit reached 3. We repeated recognition on the same images and searched 39 temperatures from 0.50 to 10.00 by 0.25, with 1,521 pairs per reader. All 529,200 original temperature scores agreed within $10^{-12}$. We optimized only validation loss and refitted the source cutoff. This changes resolution as well as range. Neither fit is an independent replication.')
    rows=[]
    for key,fit in expanded['fits'].items():
        (global_t,_),(early,late)=fit['temps']
        rows.append([key,global_t,early,late,*[f(x,6) for x in fit['nll']]])
    table('lrrrrr','Reader & Global & Early & Late & Global log loss & Two-temperature log loss',rows)
    rows=[]
    for k,result in expanded['policies'].items():
        for label,c in zip(('Global','Two temperatures'),result.values()):
            rows.append([k,label,f(c['cut'],6),c['n'],c['errors'],pct(c['coverage']),pct(c['risk']),f(c['deff'])])
    table('llrrrrrr',r'Candidate & Extended fit & v5 cutoff & Admitted & Errors & Coverage (\%) & Risk (\%) & DEFF',rows)
    par(r'\texttt{S33\_loss.csv} lists all validation losses. \texttt{S33\_decisions.csv} records the eleven selectors on each test field. The two \texttt{s33} JSON arrays preserve the early and late sums for refitting. All four extended fits exceeded the target, even though none reached the new grid boundary.')

def admission_check(data,out):
    page('S33a. Removing ID TD2 B from the admission experiment',
         r'Each column block evaluates 1,600 test fields with $G=8$ layouts. On the left, retain the decisions made with all nine layouts and filter the test rows. On the right, omit the layout from both splits before fitting, including the validation cutoffs, temperature search and unlabeled test anchors. Use eight layout-specific multiplicity terms. Neither column uses the retained test labels to fit a selector.')
    names=['Raw transfer','Agreed anchors','Anchors and guard','Temperature','Two temperatures','Pooled binomial','Layout binomial',
           'Error conformal','Layout error conformal','Extended global','Extended two']
    rows=[]
    shifts=[]
    for model,k in [('Small','5S'),('Medium','5M')]:
        x=data[model]
        for rule,title in zip(x['test_only'],names,strict=True):
            row=[model,title]
            for mode in ('test_only','both'):
                c=x[mode][rule]
                row += [c['n'],c['errors'],pct(c['coverage']),pct(c['risk']),f(c['deff'])]
            rows.append(row)
        rule='split_layout_error'
        a=out[k]['calibration']['policies'][rule]['deff']
        b=x['both'][rule]['deff']
        assert b==x['test_only'][rule]['deff']
        shifts.append(model+' from '+f(a)+' to '+f(b))
        assert all(x[mode][rule]['risk']>.05 for mode in ['test_only','both'] for rule in ['wide_global','wide_two'])
    table('llrrrrrrrrrr',r'Reader & Selector & Test only $n$ & Errors & Cov. \% & Risk \% & DEFF & Both $n$ & Errors & Cov. \% & Risk \% & DEFF',rows)
    par(r'\textbf{Concentration and calibration.} Layout error conformal DEFF falls under either deletion, '+', '.join(shifts)+r'. The extended global and two-temperature risks still exceed 5\% for both readers. The large design effects are sensitive to one layout, while the extended-grid overruns persist across the remaining mixture. Removing a layout also changes typography and case mix. This comparison cannot isolate clipping as the cause.')
    par(r'Dashes denote undefined risk or variance. Extended selectors use the 39-point grid in S33. The original grid is shown separately. Admission counts include agreements as well as disagreements.')

def stratified():
    page('S33b. Separate historical transfer tests by replacement type',
         r'PP upgrades are v4 to v5, v4 to v6 and v5 to v6. Large losses replace v5 or v6 with EasyOCR or Tesseract. Other cross-engine directions replace either external reader with v6 or EasyOCR with Tesseract. No admission means risk is undefined (---). C is native confidence. H is optical headroom. Coverage averages all directions in a row. Excess is the maximum positive risk overrun among nonempty selections in percentage points.')
    table('llrlrrrrrr',r'Population & Group & Pairs & Rule & C empty & C cov. \% & C excess & H empty & H cov. \% & H excess',panels())
    par(r'\textbf{Mechanism.} Every large-loss direction stopped before threshold application under the guard. In contrast, the guard allowed all same-family upgrades to proceed. The two empty PP selections on Shared result from cutoff transfer. Combining these two paths to zero coverage obscures whether a release alarm actually fired. All-1644 is nested with Shared and is shown as a sensitivity check only.')

def fusion(out,depth):
    page('S34. What a fitted ranking and five geometric probes cost',
         r'The RiskBlend adaptation uses a validation-only logistic regression on disagreements. The label is a regression. We center and standardize each feature on the training rows and minimize summed log loss plus half the squared coefficient norm with an unpenalized intercept. The model uses no archived failure history or neighborhood embeddings. It is an adaptation, not a replay of the original implementation.')
    rows=[]
    features=['Old confidence','New confidence','Old minus new confidence','Old entropy','New entropy','Old margin','New margin','Old minimum','New minimum','Normalized edit distance','Absolute length gap']
    for i,label in enumerate(features):
        row=[label]
        for k in LABEL:
            z=out[k]['fit']
            row.extend([f(z['coeff'][1+i],3),f(z['sd'][i],3),round(9*z['sign_consistency'][i])])
        rows.append(row)
    table('lrrrrrrrrr',r'Feature & v4 to v5 $b$ & SD & Sign & v5 to Small $b$ & SD & Sign & v5 to Medium $b$ & SD & Sign',rows)
    par('Validation regressions / disagreements in column order: '+', '.join(str(x['fit']['events'])+' / '+str(x['fit']['n']) for x in out.values())+r'. SD is across nine refits, each omitting one validation layout. Sign counts agreements with the full fit out of nine. The confidence drop is a linear combination of the confidence features. Regularization chooses one allocation of weights. Coefficients have no causal interpretation.')
    table('lrrrrrrrr',r'Migration & Changes & Base (s) & Extra decoder & Geometry (s) & T2 (s) & T4 (s) & Geom./base & T4/base',
          [[LABEL[k],r['test']['q'],f(t['base'],1),0,f(t['dg'],1),f(t['dt2'],1),f(t['dt4'],1),
            f(1+t['dg']/t['base']),f(1+t['dt4']/t['base'])] for k,r in out.items() for t in [r['test']['seconds']]])
    par(r'\textbf{Five-view comparator.} Shift by $\pm5\%$ of field height along either axis, then separately zoom by 1.05 about the center. Use bilinear interpolation and white fill. For each reader, count the fraction of the five views agreeing with its unperturbed string. Rank by incumbent fraction times one minus candidate fraction. This GRC-style control uses ten additional reads per pair. S32 reports recall and AP. See \texttt{S34\_geometry.csv} for the paired fractions, products, outcomes and elapsed seconds per disagreement.')
    par(r'\textbf{Timing.} Sum elapsed per-field times across each disagreement queue for both readers. Base includes decoding and token summaries. Geometry, T2 depth and T4 columns exclude base time. Ratios add it back. T2 times in this table are nested prefixes of T4 for all three pairs. Decoder signals require zero extra reads. Fitting, fusion arithmetic and calibration overhead are excluded. Three concurrent workers share CPU time, so sums need not equal elapsed queue time. See S35 for direct queue measurements.')

    r=depth['repeat']
    par(r'\textbf{Small T2 check.} A separate sequential run on the 476 disagreements produced the T2 scores in S32. Outside base inference, v5 and Small took '
        +f(r['seconds'][0],1)+' and '+f(r['seconds'][1],1)+r'\,s ('+f(sum(r['seconds']),1)+r'\,s total) for '
        +str(r['calls'][0])+' and '+str(r['calls'][1])+r' probes. The v5 scores agreed within $10^{-10}$ on all '+str(r['overlap'])+r' changes shared with the Medium queue. This run has a different timing protocol from the table above.')
    rows=[]
    for name,entry in out.items():
        a=entry['test']
        for rule,title in [('geo','Incumbent geometry'),('joint_geo','Joint geometry')]:
            z=a['rules'][rule]
            rows.append([LABEL[name],title,a['q'],a['events'],*[f(x,3) for x in z['hits']],f(z['ap'],4)])
    table('llrrrrrr',r'Migration & Five-view rule & Changes & Regressions & Hits at 10\% & Hits at 20\% & Hits at 30\% & AP',rows)
    par(r'Fractional hits average over tied scores at the review boundary. These are geometric consistency controls adapted to OCR, not a reproduction of the full GRC method.')

def ablations(ranking):
    page('S34a. Feature redundancy and validation-only penalty selection',
         r'We refit the S34 logistic ranking at fixed $C=1$ and with $C$ selected by cross-validation (CV). The penalty is $\|b\|^2/(2C)$ on standardized slopes. Holding out one validation layout at a time, we recompute the scaling and coefficients on the other eight. We minimize pooled out-of-fold log loss over $C\in\{0.01,0.1,1,10\}$, preferring smaller values on ties. Refit on all validation disagreements and evaluate once per specification on the unchanged test queues.')
    rows=[]
    for k,item in ranking.items():
        for p,v in item['fits'].items():
            for method,c in [('fixed',1.),('tuned',v['selected'])]:
                a=v[method]
                rows.append([LABEL[k],p,v['rank'],f(v['epv']),('CV' if method=='tuned' else 'Fixed'),f(c),
                             *[pct(x) for x in a['recall']],f(a['ap'],4),f(a['hits'][1],1)])
    table('lrrrlrrrrrr',r'Migration & Features & Rank & EPV & Penalty & $C$ & R10 (\%) & R20 (\%) & R30 (\%) & AP & Hits at 20\%',rows)
    par(r'\textbf{Specifications.} Rank is the centered validation design rank. EPV divides validation regressions by nominal slope count. The 10-feature fit removes the redundant confidence difference. The four features are incumbent confidence and token entropy, candidate minimum posterior and normalized edit distance. R10, R20 and R30 use S32 review budgets. AP uses the same uniform tie expectation.')
    hits=lambda p,m:pair(int(k['fits'][p][m]['hits'][1]) for k in ranking.values())
    assert hits('11','fixed')==hits('10','fixed')
    par(r'\textbf{At 20\% review.} Dropping the redundant feature at fixed penalty preserves '+hits('11','fixed')+
        ' hits in migration order. The compact model retrieves '+hits('4','fixed')+' at fixed penalty and '+hits('4','tuned')+
        ' after CV. Its tuned AP improves over the original fit only for v4 to v5. Fewer features raise EPV but do not ensure more stable generalization across layouts. These comparisons are exploratory.')

POLICY={'full':'Exhaustive','old':'Incumbent first','symmetric':'Symmetric','cost':'Cost aware'}

def scheduler(d,serial):
    h=d['h12']
    page('S35. Sequential timing at identical review weights',
         r'\textbf{Cost projection.} Divide H12 rounded mean T4 increments by 13, giving '+f(h['ms'][0])+' and '+f(h['ms'][1])+' ms per v5 and Medium call. This '+f(h['ratio'])+r'$\times$ ratio is a sensitivity scenario from a different host and crop set. All costs exclude both base predictions.')
    table('lrrrrrr',r'Schedule & v5 calls & Medium calls & Total & Weighted seconds & Crossover & Excess over old-first (\%)',
        [[label,*r['calls'],sum(r['calls']),f(r['seconds']),f(r.get('crossover')),f(r.get('extra_pct'))] for k,label in [('full','Exhaustive'),('old','Incumbent first'),('trace','Symmetric trace'),('online','Symmetric online')] for r in [h[k]]])
    par(r'\textbf{Sequential experiment.} One CPU lane executed three seeded permutations of the four policies (seed 13035). Cache base predictions once on 503 disagreements. Before each pass, warm up each reader on eight fields and measure 24 further reads to estimate the Medium/v5 wall-time ratio. Recreate all probe streams. Time the search and fresh inference with elapsed and process CPU clocks, excluding image loading, setup, base reads, warm-up and pilot.')
    rows=[]
    for r in read(HERE/'serial_runs.json'):
        rows.append([r['round'],r['slot'],POLICY[r['policy']],f(r['pilot'][1][0]/r['pilot'][0][0],3),
                     *r['calls'],f(r['wall'],2),f(r['cpu'],2),str(r['exact'])+'/503'])
    table('rrlrrrrrr',r'Round & Order & Policy & Pilot ratio & v5 calls & Medium calls & Wall (s) & CPU (s) & Exact weights',rows)
    table('lrrrrrr',r'Policy & Wall median (s) & Min & Max & CPU median (s) & Min & Max',
          [[title,*[f(t,2) for name in ('wall','cpu') for t in serial[k][name]]] for k,title in POLICY.items()])
    par(r'\textbf{Stopping.} Refine the highest upper bound until it falls strictly below the 101st completed product. For reader bounds $[l_r,u_r]$, the product spans $[l_o(1-u_n),u_o(1-l_n)]$. Symmetric probing refines the wider interval. Cost-aware probing compares $(u_o-l_o)(1-l_n)/c_o$ and $(u_n-l_n)u_o/c_n$ and refines the larger, incumbent on ties. These are potential reductions. All runs matched the exhaustive weights including ties.')
    host=read(HERE/'serial_host.json')
    v=host['versions']
    quota,period=map(int,host['quota'].split())
    par(r'\textbf{Environment.} '+host['cpu']+f", {quota/period:g}-core quota, {int(host['memory'])/2**30:g} GiB limit, affinity to one logical CPU. "
        +host['os']+', Linux '+host['kernel']+', Python '+host['python']+', ONNX Runtime CPU '+v['onnxruntime']+
        ', RapidOCR ONNXRuntime '+v['rapidocr-onnxruntime']+', OpenCV '+host['cv2']+' and NumPy '+v['numpy']+
        '. One thread each for intra-op, inter-op and OpenCV. This replaces the concurrent timing comparison. Other host activity remains possible. Three runs per policy describe this workload only.')

def limits():
    page('S36. From a reported number to a reproducible check',
         r'\textbf{Two levels of verification.} The offline verifier recalculates statistics from numeric observations and reruns the selection algorithms on recorded probe traces. Fresh inference additionally requires the fixed model bytes and permitted datasets. For private numeric recovery, see \texttt{tools/NUMERIC\_EXPORT.md}. No private scores have been inferred from aggregates.')
    table('lll','Scope & Available check & What remains outside that check',[
        ['Admissions','Refit both cutoffs from 200 means','Raw checkpoints remain local'],
        ['Hybrid ranking','Refit CDFs and check 20 contrasts','Input provenance depends on local extraction'],
        ['Batch latency','Check aggregate arithmetic','No original host log or individual traces'],
        ['S21, S23','Check the aggregate or score private returns','Individual readings and order key are private'],
        ['S27, S28','Audit returned counts, hashes and control transform','Original batches and 106 T4 distances missing'],
        ['S29, S30','Recompute each deletion and interval','No independent physical-document population'],
        ['S31--S34','Recompute padding, fit, risk and retrieval summaries','Disjoint sensitivity reuses known test rows'],
        ['S35','Replay bounds, calls and selection weights','Clock times depend on host load']])
    audit = read(ROOT/'audit_s21_human/agreement.json')
    a = audit['A_to_B']
    n = audit['n']
    assert audit['A_reference_exact_all'] and audit['B_reference_exact_all']
    par(r'\textbf{Human check of the S21 and S23 references.} The two experiments share one set of mock identifiers. Two human annotators independently transcribed each identifier once from a photo and scan shown together in randomized row order. Each finalized all responses before seeing the other annotator’s answers, OCR predictions or historical references. The separate kit in \texttt{audit\_s21\_human/calibration\_12/} covers 12 calibration identifiers. Completion of that round was reported separately. Its aggregate was unavailable for verification, so the agreement statistics below cover only the test set. We normalized Unicode to NFC and collapsed whitespace while retaining case and punctuation. '
        +rf"The two returns agreed on {n-a['different']}/{n} test identifiers (whole-string Cohen's $\kappa={a['kappa']:.2f}$, character error rate {a['cer']:.2f}). "
        +r'The character error rate divides total edit distance by the character count in form A. All 36 identifiers were distinct, so we emphasize exact matches over $\kappa$.')
    par(r'\textbf{Reference comparison.} Both returns matched the ordered SHA-256 digest of the corrected test references. Comparing the two pinned reference files shows that the initial AI transcription differed from the corrected one on one test identifier. The single difference per annotator against that first version follows from these checks. Exact agreement refers to normalized strings. Raw keystrokes were not compared.')
    table('lrrrr',r'Comparison & Matched & Different & $\kappa$ & CER',[
        ['Annotator A vs B','36/36',0,'1.00','0.00'],
        ['A vs initial AI, B vs initial AI (each)','35/36',1,'---','---'],
        ['A vs corrected, B vs corrected (each)','36/36',0,'---','---']])
    par(r'\textbf{Photo windows.} The S21 traces give three errors per reader before correction and two after. Both corrected errors were shared by v3 and v4. The S23 v5 and Medium traces also have two errors per reader, both shared within that pair. Neither replacement produced a regression in these 36 windows. The public verifier recounts these outcomes. Recomputing human agreement requires both private forms and their order key.')
    par(r'\textbf{Scope.} We excluded the synthetic diffusion corpus IDNet (arXiv:2408.01690) because of archive scale and access constraints. Additional synthetic designs could test transfer across renderers. They cannot supply the unseen physical documents, capture histories and exposure records required by S14.')
    par(r'\textbf{Operational lesson.} Preserve immutable weight and vocabulary hashes, a reference pixel output, transformation flags, batch membership and validation scores. With only the migrated model name and a matching source photograph, even a successful decode leaves multiple explanations for a changed prediction.')

def wide_result():
    result=read(HERE/'s33_extended.json')['policies']['Medium']
    ratios=[f"{v['errors']}/{v['n']}" for v in result.values()]
    return 'A finer post-hoc grid through 10 gave '+ratios[0]+' and '+ratios[1]+' for the two calibrated rules.'

def findings(out,d):
    a=out['5S']['test']
    b=out['5M']['test']
    r=b['rules']
    v=out['5M']['calibration']['policies']
    m=read(HERE/'serial_summary.json')
    joint=read(HERE/'depth_summary.json')['scores']['5S']['joint']
    compact=read(HERE/'sensitivity.json')['ranking']['5M']['fits']['4']['tuned']
    def policy(k):
        return str(v[k]['errors'])+'/'+str(v[k]['n']) if v[k]['n'] else 'no admissions'
    z=sum(d[s][k]['residual']['changed'] for s in ['wide_midv','wide_doc'] for k in ['5','M'])
    assert z==0
    return (r'\paragraph{Size, calibration and ranking.} '
      +f"Small read {a['new']:,} of 1,800 fields correctly and broke {a['events']} v5 readings. Its decoder still has 18,710 classes versus 504 for v5. At 20\\%, joint T2 found {joint['hits'][1]:g} of these regressions, joint T4 found {a['rules']['joint_t4']['hits'][1]:g} and low entropy found {a['rules']['entropy']['hits'][1]:g}. "
      +f"For Medium, the RiskBlend adaptation found {r['fusion']['hits'][1]:g} of 49 regressions, its tuned four-feature variant {compact['hits'][1]:g} and five-view geometric consensus {r['joint_geo']['hits'][1]:g}. "
      +f"Raw transfer and the coarse global and two-temperature fits gave {policy('raw')}, {policy('temp')} and {policy('step')}, respectively (errors/admissions, S33). "
      +wide_result()+'\n\n'
      +r'\paragraph{Time at fixed yield.} '
      +f"At the mobile cost ratio, symmetric probing costs {d['h12']['online']['extra_pct']:.1f}\\% more than incumbent-first despite using fewer calls. "
      +r'With one OCR lane, median elapsed seconds over three rounds were '
      +', '.join(f(m[k]['wall'][0],1) for k in POLICY)
      +r' for exhaustive, incumbent-first, symmetric and cost-aware probing. All 12 passes matched all 503 exhaustive weights (S35).'+'\n')

def cost():
    m=read(HERE/'serial_summary.json')
    keys=('old','symmetric','cost')
    saving=100*(1-m['cost']['wall'][0]/m['old']['wall'][0])
    def count(k):
        values=[x[1] for x in m[k]['calls']]
        if min(values)==max(values):return f'{values[0]:,}'
        return f'{min(values):,}--{max(values):,}'
    trace=read(HERE/'diagnostics.json')['h12']
    total=sum(trace['full']['calls'])
    saved=total-sum(trace['trace']['calls'])
    assert total==13078 and saved==3660 and f(100*saved/total,1)=='28.0'
    return (r'Bounds let us skip a field when its best possible score falls below the review boundary. Symmetric replay saved 3,660 of 13,078 calls (28.0\%, S26). On the live queue, incumbent-first, symmetric and cost-aware probing used '
            +', '.join(count(k) for k in keys)+' Medium calls, respectively. Median process CPU times were '
            +', '.join(f(m[k]['cpu'][0],1) for k in keys)+r'\,s in that order (S35). Cost-aware probing reduced median elapsed time by '+f(saving,1)+r'\% relative to incumbent-first on this queue. Count calls by reader when comparing schedules.'+'\n')

if __name__=='__main__':
    out=read(HERE/'comparisons.json')
    d=read(HERE/'diagnostics.json')
    decomposition(read(HERE/'layouts.json'))
    batching(d)
    sensitivity=read(HERE/'sensitivity.json')
    depth=read(HERE/'depth_summary.json')
    retrieval(out,depth,read(HERE/'models.json'),sensitivity['ranking'])
    calibration(out)
    admission_check(sensitivity['admission'],out)
    stratified()
    fusion(out,depth)
    ablations(sensitivity['ranking'])
    scheduler(d,read(HERE/'serial_summary.json'))
    limits()
    for path,s in [(PAPER/'generated/cost.tex',cost()),(PAPER/'generated/tab2_transfer.tex',main_table()),(PAPER/'supplementary/extension.tex',''.join(lines)),(PAPER/'generated/findings.tex',findings(out,d))]:
        if '--write' in sys.argv:path.write_text(s)
        assert path.read_text()==s,path
    print('Verified S30 to S36 and the linked paper paragraphs')
