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

def retrieval(out,d,models):
    page('S32. Reader size and regression retrieval on the same 1,800 test fronts',
         r'The same field rectangles and exact-match labels apply to each pair. A smaller v6 conversion reduces the file-size difference from v5. Neither v6 model matches the v5 vocabulary. File bytes and decoder classes describe the executed binaries. They do not count trainable parameters. Full SHA-256 values appear in \texttt{revision13/models.json}.')
    table('lrrl','Reader & ONNX bytes & Classes & Digest prefix',[[x,v['bytes'],v['classes'],r'\texttt{'+v['sha256'][:16]+'}'] for x,v in zip(['v4','v5 Latin Mobile','v6 Small','v6 Medium'],models.values())])
    rows=[]
    for key,s in out.items():
        a=s['test']
        rows.append([LABEL[key],a['old'],a['new'],pct(a['old']/1800),pct(a['new']/1800),a['q'],a['events'],a['fixes'],a['double'],pair([round(a['q']*j/10) for j in (1,2,3)])])
    table('lrrrrrrrrl',r'Migration & Old correct & New correct & Old \% & New \% & Changed & Regressions & Repairs & Both wrong, changed & Budgets',rows)
    rows=[]
    for name,title in [('conf','Confidence'),('minimum','Minimum posterior'),('entropy','Low entropy'),('margin','Margin'),('gini','Low token Gini'),('joint_conf','Joint confidence'),('joint_entropy','Joint entropy'),('fusion','RiskBlend adaptation'),('t4','Incumbent T4'),('joint_geo','Joint geometry'),('joint_t2','Joint T2'),('joint_t4','Joint T4')]:
        row=[title]
        for k in LABEL:
            x=d['t2'].get(k) if name=='joint_t2' else out[k]['test']['rules'][name]
            row+=[' / '.join(f(v*100,1) for v in x['recall']),f(x['ap'],3)] if x else ['---','---']
        rows.append(row)
    table('llrlrlr','Score & v4 to v5 recall & AP & v5 to Small recall & AP & v5 to Medium recall & AP',rows)
    par(r'Each recall cell lists percentages at 10, 20 and 30\% of changes. Boundary ties receive equal fractional review weights. AP sums precision after each complete tied group times its recall increment. This differs from historical random tie ordering. Single signals use high incumbent reliability. Joint scores multiply that reliability by one minus candidate reliability. Low entropy and low Gini use one minus the corresponding statistic. T2 scores come from the two existing depth traces. Small has no recorded T2 score. All comparisons are exploratory.')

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

def stratified():
    page('S33b. Separate historical transfer tests by replacement type',
         r'PP upgrades are v4 to v5, v4 to v6 and v5 to v6. Large losses replace v5 or v6 with EasyOCR or Tesseract. Other cross-engine directions replace either external reader with v6 or EasyOCR with Tesseract. No admission means risk is undefined (---). C is native confidence. H is optical headroom. Coverage averages all directions in a row. Excess is the maximum positive risk overrun among nonempty selections in percentage points.')
    table('llrlrrrrrr',r'Population & Group & Pairs & Rule & C empty & C cov. \% & C excess & H empty & H cov. \% & H excess',panels())
    par(r'\textbf{Mechanism.} Every large-loss direction stopped before threshold application under the guard. In contrast, the guard allowed all same-family upgrades to proceed. The two empty PP selections on Shared result from cutoff transfer. Combining these two paths to zero coverage obscures whether a release alarm actually fired. All-1644 is nested with Shared and is shown as a sensitivity check only.')

def fusion(out):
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
          [[LABEL[k],r['test']['q'],f(t['base'],1),0,f(t['dg'],1),f(t['dt2'],1) if k!='5S' else '---',f(t['dt4'],1),
            f(1+t['dg']/t['base']),f(1+t['dt4']/t['base'])] for k,r in out.items() for t in [r['test']['seconds']]])
    par(r'\textbf{Five-view comparator.} Shift by $\pm5\%$ of field height along either axis, then separately zoom by 1.05 about the center. Use bilinear interpolation and white fill. For each reader, count the fraction of the five views agreeing with its unperturbed string. Rank by incumbent fraction times one minus candidate fraction. This GRC-style control uses ten additional reads per pair. S32 reports recall and AP. See \texttt{S34\_geometry.csv} for the paired fractions, products, outcomes and elapsed seconds per disagreement.')
    par(r'\textbf{Timing.} Sum elapsed per-field times across each disagreement queue for both readers. Base includes decoding and token summaries. Geometry, T2 depth and T4 columns exclude base time. Ratios add it back. T2 times are nested prefixes without a separate T2 run. Decoder signals require zero extra reads. Fitting, fusion arithmetic and calibration overhead are excluded. Three concurrent workers share CPU time, so sums need not equal elapsed queue time. See S35 for direct queue measurements.')

    rows=[]
    for name,entry in out.items():
        a=entry['test']
        for rule,title in [('geo','Incumbent geometry'),('joint_geo','Joint geometry')]:
            z=a['rules'][rule]
            rows.append([LABEL[name],title,a['q'],a['events'],*[f(x,3) for x in z['hits']],f(z['ap'],4)])
    table('llrrrrrr',r'Migration & Five-view rule & Changes & Regressions & Hits at 10\% & Hits at 20\% & Hits at 30\% & AP',rows)
    par(r'Fractional hits average over tied scores at the review boundary. These are geometric consistency controls adapted to OCR, not a reproduction of the full GRC method.')

def scheduler(d):
    h=d['h12']
    page('S35. Fewer calls can cost more time',
         r'\textbf{Cost projection.} Divide H12 rounded mean T4 increments by 13, giving '+f(h['ms'][0])+' and '+f(h['ms'][1])+' ms per v5 and Medium call. This '+f(h['ratio'])+r'$\times$ ratio is a sensitivity scenario from a different host and crop set. All costs exclude both base predictions.')
    table('lrrrrrr',r'Schedule & v5 calls & Medium calls & Total & Weighted seconds & Crossover & Excess over old-first (\%)',
        [[label,*r['calls'],sum(r['calls']),f(r['seconds']),f(r.get('crossover')),f(r.get('extra_pct'))] for k,label in [('full','Exhaustive'),('old','Incumbent first'),('trace','Symmetric trace'),('online','Symmetric online')] for r in [h[k]]])
    par(r'\textbf{Live queue.} Each lane first reads all 503 crops with both recognizers. A further 24 pilot reads per reader on the first fields estimate $c_n/c_o$ by mean wall time. For each policy, start with fresh probe streams. Stop only when the best unfinished upper bound is strictly below the 101st completed product, leaving ties eligible. For score brackets $[l_r,u_r]$, the product lies in $[l_o(1-u_n),u_o(1-l_n)]$. On the largest remaining upper bound, symmetric probing chooses the wider reader interval. Cost-aware probing compares $(u_o-l_o)(1-l_n)/c_o$ and $(u_n-l_n)u_o/c_n$ and refines the larger, incumbent on ties. These are potential reductions, not expectations estimated from labels.')
    rows=[]
    for k,label in [('full','Exhaustive'),('old','Incumbent first'),('symmetric','Symmetric online'),('cost','Cost aware')]:
        v=d['scheduler'][k]
        rows.append([label,*map(lambda x:f(x,1),v['seconds']),f(v['median'],1),
                     pair(map(f,v['ratio'])),pair(r[0] for r in v['calls']),pair(r[1] for r in v['calls'])])
    table('lrrrrlll',r'Policy & Round 1 (s) & Round 2 & Round 3 & Median & Pilot ratios & v5 calls & Medium calls',rows)
    par(r'\textbf{Measured elapsed time.} Four simultaneous lanes used a seeded permutation and cyclic rotations (seed 13027). Rounds are positions within lanes, without synchronization. Timing includes queue management and recognition after warm-up, excluding file input, model setup, pilot and base reads. Each of the 12 executions preserved all 503 exhaustive selection weights, including ties. These are three observations per policy under contention, not isolated processor times or a deployment performance guarantee.')
    par(r'\textbf{Environment.} AMD EPYC 9V74, four-core quota and 32 GiB memory limit. Debian 13, Linux 6.18.64, Python 3.12.14, ONNX Runtime CPU 1.22.1, RapidOCR ONNXRuntime 1.4.4, OpenCV 4.11.0.86 and NumPy 2.3.5. One intra-op, inter-op and OpenCV thread per lane. Other OCR and verification jobs shared the quota.')

def limits():
    page('S36. From a reported number to a reproducible check',
         r'\textbf{Two levels of verification.} The offline verifier recalculates statistics from numeric observations and reruns the selection algorithms on recorded probe traces. Fresh inference additionally requires the fixed model bytes and permitted datasets. The archive guide gives commands and a file-level release boundary.')
    table('lll','Scope & Available check & What remains outside that check',[
        ['Admissions','Reconstruct totals and stratified intervals','No 200 individual development and pilot confidences'],
        ['Hybrid ranking','Inspect archived contrasts','No development ranks or empirical CDFs'],
        ['Batch latency','Check aggregate arithmetic','No original host log or individual traces'],
        ['S21, S23','Check the aggregate or score private returns','Individual readings and order key are private'],
        ['S27, S28','Audit returned counts, hashes and control transform','No original batches or 106 individual T4 distances'],
        ['S29, S30','Recompute each deletion and interval','No independent physical-document population'],
        ['S31--S34','Recompute padding, fit, risk and retrieval summaries','Known test layouts and partly shared scenes'],
        ['S35','Replay bounds, calls and selection weights','Clock measurements depend on system load']])
    audit = read(ROOT/'audit_s21_human/agreement.json')
    a = audit['A_to_B']
    n = audit['n']
    assert audit['A_reference_exact_all'] and audit['B_reference_exact_all']
    par(r'\textbf{Human check of the S21 and S23 references.} The two experiments share one set of mock identifiers. Two human annotators independently transcribed each identifier once from a photo and scan shown together in randomized row order. Each finalized all responses before seeing the other annotator’s answers, OCR predictions or historical references. The 12 calibration identifiers were excluded. We normalized Unicode to NFC and collapsed whitespace while retaining case and punctuation. '
        +rf"The two returns agreed on {n-a['different']}/{n} test identifiers (whole-string Cohen's $\kappa={a['kappa']:.2f}$, character error rate {a['cer']:.2f}). "
        +r'The character error rate divides total edit distance by the character count in form A. All 36 identifiers were distinct, so we emphasize exact matches over $\kappa$.')
    par(r'\textbf{Reference comparison.} Both returns matched the ordered SHA-256 digest of the corrected test references. Comparing the two pinned reference files shows that the initial AI transcription differed from the corrected one on one test identifier. The single difference per annotator against that first version follows from these checks. Exact agreement refers to normalized strings. Raw keystrokes were not compared.')
    table('lrrrr',r'Comparison & Matched & Different & $\kappa$ & CER',[
        ['Annotator A vs B','36/36',0,'1.00','0.00'],
        ['A vs initial AI, B vs initial AI (each)','35/36',1,'---','---'],
        ['A vs corrected, B vs corrected (each)','36/36',0,'---','---']])
    par(r'\textbf{Photo windows.} The S21 traces give three errors per reader before correction and two after. Both corrected errors were shared by v3 and v4. The S23 v5 and Medium traces also have two errors per reader, both shared within that pair. Neither replacement produced a regression in these 36 windows. The public verifier recounts these outcomes. Recomputing human agreement requires both private forms and their order key.')
    par(r'\textbf{Acquisition.} The metadata endpoint for IDNet (arXiv:2408.01690) returned HTTP 403 at the network tunnel. No archive was sampled. The optional runner verifies publisher checksums, freezes a local manifest before inference and separates calibration from test by image. Its schema adapter has been tested on fixtures only. The planned 20 IDNet types and nine DocXPand layouts would describe two synthetic benchmarks. Counting types does not establish 29 independent designs or add physical IDs.')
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
    m=d['scheduler']
    def policy(k):
        return str(v[k]['errors'])+'/'+str(v[k]['n']) if v[k]['n'] else 'no admissions'
    z=sum(d[s][k]['residual']['changed'] for s in ['wide_midv','wide_doc'] for k in ['5','M'])
    assert z==0
    return (r'\paragraph{Size, calibration and ranking.} '
      +f"Small read {a['new']:,} of 1,800 fields correctly and broke {a['events']} v5 readings. Its decoder still has 18,710 classes versus 504 for v5. At 20\\%, joint T4 retrieved {a['rules']['joint_t4']['hits'][1]:g} of these regressions versus {a['rules']['entropy']['hits'][1]:g} for low entropy (S32). "
      +f"For Medium, the validation-fitted RiskBlend adaptation retrieved {r['fusion']['hits'][1]:g} of 49 regressions and five-view geometric consensus retrieved {r['joint_geo']['hits'][1]:g} (S34). "
      +f"Raw transfer and the original global and two-temperature fits gave {policy('raw')}, {policy('temp')} and {policy('step')}, respectively (errors/admissions, S33). "
      +wide_result()+'\n\n'
      +r'\paragraph{Time at fixed yield.} '
      +f"At the H12 cost ratio, symmetric probing costs {d['h12']['online']['extra_pct']:.1f}\\% more than incumbent-first despite using fewer calls. "
      +r'On a shared CPU, median elapsed seconds across three runs were '
      +', '.join(f(m[k]['median'],1) for k in ('full','old','symmetric','cost'))
      +r' for exhaustive, incumbent-first, symmetric and cost-aware probing, respectively. All preserved the same 503 selection weights (S35).'+'\n')

if __name__=='__main__':
    out=read(HERE/'comparisons.json')
    d=read(HERE/'diagnostics.json')
    decomposition(read(HERE/'layouts.json'))
    batching(d)
    retrieval(out,d,read(HERE/'models.json'))
    calibration(out)
    stratified()
    fusion(out)
    scheduler(d)
    limits()
    for path,s in [(PAPER/'generated/tab2_transfer.tex',main_table()),(PAPER/'supplementary/extension.tex',''.join(lines)),(PAPER/'generated/findings.tex',findings(out,d))]:
        if '--write' in sys.argv:path.write_text(s)
        assert path.read_text()==s,path
    print('Verified S30 to S36 and the linked paper paragraphs')
