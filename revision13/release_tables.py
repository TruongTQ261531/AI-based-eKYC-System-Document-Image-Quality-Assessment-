"""Companion tables and the corresponding text in the main paper."""
from render import HERE, PAPER, read, sys, LABEL, lines, page, par, table, f, pct

READER=['v4','v5','v6','EasyOCR','Tesseract']


def matched(d):
    page('S30a. Hold the inspection count fixed',
         r'The two budgets for each replacement are the 20\% counts on the nine- and eight-layout queues. We apply each count to each queue after reranking. The third roster excludes just the 64 out-of-frame fields across the full test set. Fewer than 64 changes may disappear because some fields had matching predictions.')
    rows=[]
    for migration,records in d['fixed'].items():
        for r in records:
            rows.append([LABEL[migration],{'all':'Nine layouts','omit':'Omit ID TD2 B','inside':'In frame'}[r['panel']],
                         r['n'],r['events'],r['k'],*[f(h,1) for h in r['hits']],*[f(v) for v in r['delta']]])
    table('llrrrrrrrr',r'Replacement & Roster & Changes & Breaks & Reviews & Joint & Conf. & Entropy & J minus C (pp) & J minus E (pp)',rows)
    par(r'The hit columns count regressions found by joint T4, high incumbent confidence and low incumbent entropy. Differences divide by the regression count on that roster. Neither comparison holds the identities of all available regressions fixed.')
    par(r'\textbf{What changes the ordering?} With Small, moving between the two review limits reverses both gaps even with all layouts present. With Medium, removing the layout leaves all three hit counts unchanged at 101 reviews, yet changes the outcome at 62. Removing only out-of-frame boxes does not reproduce the latter change. For v4 to v5, joint T4 trails confidence in all six cells. These are descriptive checks on selected queues.')
    e=d['economics']
    par(r'\textbf{Separate mobile scenario.} At '+pct(e['rate'])+
        r'\% observed regressions among changes, a hypothetical ten-point recall gain corresponds to '+f(e['hits_gain'],1)+
        ' expected hits per similar queue. Dividing the full '+str(e['calls'])+'-call ceiling by this gain gives '+
        f(e['ratio'],0)+' calls per additional hit. With ten hits already found, only '+str(e['residual'])+
        ' further hits are possible on these exact labels. A confidence interval on a population difference is not a forecast for this particular queue.')


def disjoint(d):
    groups=d['folds']
    page('S33c. Predicting on held-out layouts after purging test scenes',
         r'We exclude all '+str(d['removed'])+' validation fields sharing any of the '+str(d['shared'])+
         r' common scene identifiers with the test split. In fold $g$, we also remove layout $g$ from validation and evaluate only its 200 test fields. Every test row is held out exactly once. The released scene keys encode equality alone. The check is retrospective and does not add physical documents.')
    table('l'+'r'*9,'Held-out layout & '+' & '.join(str(r['layout']) for r in groups),
          [['Fitting fields']+[r['n'] for r in groups],['Fitting scenes']+[r['groups'] for r in groups]])
    par(r'\textbf{Fixed local review.} Each layout receives the nearest integer to 20\% of its disagreements. No cross-fold comparison of fitted scores is required. Both fits use the 11-feature S34 model with $C=1$, standardized within the fitting set. The full fit uses all validation rows. The holdout fit excludes both shared scenes and the target layout.')
    table('lrrrrrrrr','Replacement & Changes & Breaks & Reviews & Conf. & Entropy & Joint T4 & Full fit & Holdout fit',
          [[LABEL[k],*[f(x,0) for x in r[:-1]],f(base[-1],1),f(r[-1],1)]
           for k,r,base in zip(LABEL,d['queue'],d['reference'])])
    par(r'\textbf{Cutoff transfer.} We fit the expanded temperature grid separately for source and target on the allowed validation fields, then transfer the v5 cutoff selected at 5\% empirical risk. Counts are pooled across the nine held-out layouts. The reference column uses the full validation fit. Grid order breaks exact loss ties. The two-temperature model splits after the fourth emitted token.')
    rows=[]
    for reader,base,clean in zip(['Small','Medium'],d['base']['results'],d['admitted']):
        for method,(b,u),(n,x) in zip(['Raw','Global','Two temperatures'],base,clean):
            rows.append([reader,method,f'{u}/{b}',pct(u/b),f'{x}/{n}',pct(n/1800),pct(x/n)])
    table('llrrrrr',r'Candidate & Rule & Full err./adm. & Risk (\%) & Holdout err./adm. & Coverage (\%) & Risk (\%)',rows)
    par(r'Both temperature rules exceed the empirical target for each candidate under the exclusion. Removing scene and layout overlap from fitting is insufficient to guarantee risk control. The nine training sets overlap one another. Their fitted models are not nine independent replications.')


def recovered(d):
    page('S36a. Refit and rerank from the released numeric arrays',
         r'The two ordered lists per reader contain 60 development and 40 pilot means. The inclusive 80th highest observation yields the S27 cutoff. Separately, each development set for a panel and reader contains sorted confidence, null-gated T4 and T2 values. These marginal lists contain no transcriptions or original row links.')
    table('lrrrr','Reader & Cutoff & DEV accepted & Pilot accepted & Total accepted',
          [[key,f(r['cut'],4),r['dev'],r['pilot'],r['accepted']] for key,r in zip(['v5','Medium'],d['fits'])])
    par(r'For each test score, take the fraction of development observations strictly below it plus half the tied fraction. Average the confidence and headroom ranks. All 20 T4 differences against confidence agree with the earlier summaries within $10^{-8}$ pp. The paired jackknife deletes a template or ID from the evaluation while keeping the development arrays fixed. We adjust within each panel and depth across five readers.')
    rows=[]
    for r in d['results']:
        h=r['t4']
        rows.append([r['panel'],READER[['rapid_v4','rapid_v5','pp_v6','easyocr_en_g2','tesseract_v5'].index(r['reader'])],
                     r['n'],f(r['confidence'],4),f(h['auc'],4),f(h['delta']),f(h['lo']),f(h['hi']),
                     f(h['holm'],4) if h['holm']>=.0001 else 'below 0.0001',f(r['t2']['delta'])])
    table('llrrrrrrrr',r'Panel & Reader & Fields & C AUROC & Hybrid T4 & Gain (pp) & Lower & Upper & Holm $p$ & T2 gain (pp)',rows)
    par(r'Limits are pointwise 95\% jackknife intervals for the T4 gain. T2 uses its own development array. \texttt{midv\_ranks.csv} records each transform by within-panel order. The 1,492 shared crops recur in the full studio roster. Reproducing the summaries checks consistency with the extracted scores. It cannot authenticate the original images or recover the 106 S28 distances.')


def passports(p):
    page('S36b. Fixed windows and a second source of document-number evidence',
         r'The 36 test passports each have two views. Using the same rectification and visible-number window per template, we also read a separate strip for line two of the machine-readable zone (MRZ). Reviewers need the permitted source images for new recognition. The released binary traces contain neither zone text nor visible values.')
    par(r'On the $1000\times690$ rectified image the horizontal interval is $[26,974)$. The vertical intervals are $[591,634)$, $[608,651)$ and $[601,650)$ for Azerbaijan, Latvia and Serbia. We fixed the bands using gradients on calibration images. The two reads use the same OCR engine and may share errors.')
    par(r'We uppercase and remove whitespace. A usable second line must contain 44 characters, a parsable nine-symbol document number and a decimal check digit in position ten. Multiply digits, letters valued 10--35 and zero-valued fillers by repeating weights 7, 3, 1. The sum modulo ten must equal the digit. Admission requires both this check and exact agreement with the padded visible number. We do not check the composite digit, validate authenticity or replace the visible value.')
    rows=[]
    for r in p:
        rows.append([['v5','Medium'][r['reader']],['Photo','Scan'][r['mode']],r['n'],r['correct'],r['fold'],
                     r['usable'],r['valid'],r['agree'],r['wrong_pass'],r['lost']])
    table('llrrrrrrrr','Reader & View & Fields & Raw correct & Folded & Usable & Valid digit & Accepted & Wrong accepted & Correct lost',rows)
    par(r'The two visible photo errors per reader remain after normalization. In each case the second line has the correct number and passes its digit check, so disagreement blocks admission. The v5 scan loss arises from an unusable line. No scan errors are available for correctness AUROC. This small selected comparison gives no estimate for ID cards.')
    par(r'\textbf{Different population.} The six unchanged admissions on M20-CAP involve five Spanish ID captures and one Finnish ID capture. Excluding two case-only discrepancies leaves three Spanish changes to digits and one Finnish change to other characters. This classification is a replay of the recorded difference categories. It is not an MRZ replay on those cards.')


def write(name,content):
    p=PAPER/name
    if '--write' in sys.argv:p.write_text(content)
    assert p.read_text()==content,p



def dense(d):
    doc=d['doc']
    paired=d['paired'][2]
    page('S32a. Dense perturbations and confidence on the same views',
         r'All 1,800 DocXPand test crops and 72 MIDV passport windows have a nonempty base reading for both readers. For each axis we evaluate 16 ordered severities from 1/16 to 1. A violation requires a mismatch followed by an exact recovery. We count each crop once per axis and once in the union for that reader.')
    rows=[]
    for name,series in [('DocXPand',doc),('Photo',d['paired'][0]),('Scan',d['paired'][1])]:
        for j,reader in enumerate(['v5','Medium']):
            rows.append([name,reader,series['n'],*series['axes'][j],series['any'][j],pct(series['any'][j]/series['n'])])
    table('llrrrrrr',r'Panel & Reader & Crops & Blur & Scale & Contrast & Any axis & Any (\%)',rows)
    par('On DocXPand, '+str(doc['affected_changes'])+' of 503 changes and '+str(doc['affected_events'])+
        r' of 49 breaks show a violation in at least one reader. Replaying bisection from these samples recovers all 3,744 T4 scores to absolute tolerance $10^{-10}$. A finite grid can miss further recoveries. Grid48 averages all match indicators. Prefix averages the fractions before the first departure on each axis. Grid6 and Grid12 use the H3 severity sets. Each grid and the prefix use a null gate.')
    labels={'native':'Native confidence','entropy':'Low token entropy','T2':'T2','T4':'T4',
            'tta_mean':'TTA mean confidence','tta_raw':'TTA edit similarity','tta_sim':'TTA gated similarity','tta_exact':'TTA gated exact',
            'warp_mean':'Warp mean confidence','warp_raw':'Warp edit similarity','warp_sim':'Warp gated similarity','warp_exact':'Warp gated exact',
            'grid6':'Grid6','grid12':'Grid12','grid48':'Grid48','prefix':'Prefix','hybrid':'Streaming hybrid'}
    rows=[]
    for key,label in labels.items():
        r=doc['scores'][key]
        old,joint=r['old'],r['joint']
        auc=paired['scores'].get(key,dict(auc=[None,None]))['auc']
        rows.append([label,*[f(x,3) for x in r['auc']+auc],f(old['hits'][1],2),f(joint['hits'][1],2),f(old['ap'],4),f(joint['ap'],4)])
    table('lrrrrrrrr','Score & Doc v5 & Doc M & MIDV v5 & MIDV M & Old hits & Joint hits & Old AP & Joint AP',rows)
    par(r'The first four columns give correctness AUROC. MIDV pools both views descriptively. Only two photo errors per reader and zero scan errors were observed. No hybrid was fitted for these windows. Hits and expected AP use only the DocXPand queue (101 reviews, 503 changes, 49 regressions). Old uses the v5 score. Joint multiplies it by one minus the Medium score. All ties receive their expected weight.')
    par(r'Five mild views use blur, contrast, two rotations and resampling. Five other views use smooth random displacements on a $4\times9$ lattice, zero at the border nodes and bounded there and at interior nodes by 7\% of crop height per coordinate before bicubic interpolation (seed 1401). This is an adaptation. Mean confidence and ungated edit similarity use exactly the same five calls per reader. Gating adds one query.')


def numeric_trace(d):
    page('S36c. Validation replay and a reference-digit sensitivity check',
         r'For DocXPand, we obtain confidence and headroom from all validation crops for each of two readers. Source and candidate use separate reference distributions. Field ranks are computed without test labels. The per-field durations in this run describe acquisition under shared load and do not enter the S35 timing comparison.')
    def counts(x):
        return f'{x[1]}/{x[0]}' if x else '---'
    table('lrrrrr','Reader & Extra DEV calls & Own cutoff & Validation errors/admitted & Test at own cutoff & Test at v5 cutoff',
          [[name,r['calls'],f(r['cut'],6),counts(r['dev']),counts(r['test']),counts(r['transfer'])]
           for name,r in zip(['v5','Medium'],d['fits'])])
    par(r'The cutoff accepts the largest whole-tie prefix with at least 12 fields and at most 5\% empirical error. The test at the v5 cutoff on Medium reproduces the raw transfer decision. The sorted marginal lists in S36a pertain to a different experiment. This replay reads the DocXPand source images again.')
    par(r'\textbf{Reference-digit sensitivity.} On synthetic fronts with a 36- or 44-character annotated second line, require the first nine symbols to encode the reference field and to pass the recorded document-number check digit. We then compare the predicted field digit against this known digit. This is an oracle check. Unlike S36b, it assumes a correct digit and does not recognize the MRZ. A collision can leave an incorrect value admissible.')
    table('lrrrr','Reader & Eligible fields & Exact errors & After folding & Wrong with matching digit',
          [[label,r['n'],r['raw_errors'],r['fold_errors'],r['passed_wrong']] for label,r in zip(['v5','Medium'],d['oracle'])])
    par(r'\textbf{Scope of replay.} The source bundle exposes perturbation distances and five-view confidence values, base correctness and check outcomes, with no identity strings. The verifier replays bisection, computes rankings and reconstructs admissions. Recognition additionally requires the image and model bytes under their respective terms. Rebuilding the PDFs from the released tables is a separate check from regenerating their statistical inputs.')


def composition(d):
    page('S32b. Where the review slots go',
         r'We keep all 503 changes. Exactly 49 are regressions, 204 are repairs and 250 change one incorrect value into another. Each ranking receives 101 reviews. The first three count columns sum to 101 before rounding. The layout column overlaps all three categories. The last columns rerank the 309 changes remaining after removing ID TD2 B, which leaves 48 regressions.')
    rows=[]
    q=d['doc']['scores']
    for key,label in [('native','Confidence'),('entropy','Low entropy'),('T4','T4'),('grid48','Grid48'),('hybrid','Hybrid'),
                      ('tta_mean','TTA confidence'),('tta_raw','TTA similarity'),('warp_mean','Warp confidence'),('warp_raw','Warp similarity')]:
        for policy in ('old','joint'):
            r=q[key][policy]
            rows.append([label,policy,*[f(x,2) for x in r['composition']+r['omit']]])
    table('llrrrrrr','Signal & Rule & Breaks & Repairs & Both wrong & ID TD2 B & Breaks at 101 & Breaks at 62',rows)
    par(r'\textbf{Same views, different ranking.} The old rule uses the incumbent alone. The joint rule multiplies that score by one minus the candidate score. A weak candidate score can raise priority even when both predictions are wrong. The joint TTA confidence product allocates 90 slots to such changes. The incumbent mean allocates eight. This descriptive decomposition does not show that every low candidate score comes from an unreadable field.')
    par(r'\textbf{Cost.} The incumbent mean requires five additional calls. Its joint version requires ten. Low incumbent entropy uses token probabilities from base recognition when exposed. On this queue, averaging incumbent confidence over smooth grid warps and sorting by low incumbent entropy both retrieve 31 breaks. Equal totals need not identify the same fields.')


def main_probes(d):
    q=d['doc']
    s=q['scores']
    def hits(key,mode='joint'):
        return f"{s[key][mode]['hits'][1]:g}"
    return (r'\paragraph{Does bisection miss recoveries?} '
            +f"At 16 severities per axis, {q['any'][0]:,} v5 and {q['any'][1]:,} Medium readings out of 1,800 recovered after a mismatch on at least one axis. "
            +f"Of 49 regressions, {q['affected_events']} showed such a recovery in at least one reader. At 101 reviews the dense match fraction found {hits('grid48')} expected regressions, the initial run of matches {hits('prefix')} and joint T4 {hits('T4')}. "
            +f"All three trailed low incumbent entropy ({hits('entropy','old')}). The search can miss changes, but removing bisection alone did not close this gap.\n\n"
            +r'\paragraph{Mean confidence versus consistency.} '
            +f"On five mild views, incumbent mean confidence found {hits('tta_mean','old')} regressions versus {s['tta_raw']['old']['hits'][1]:.1f} expected for mean edit similarity. "
            +f"With grid warps the counts were {hits('warp_mean','old')} and {hits('warp_raw','old')}. "
            +f"Applying the joint product to the two means found just {hits('tta_mean')} regression. "
            +f"Of 101 slots, {s['tta_mean']['joint']['composition'][2]:g} went to changes between two wrong answers. "
            +f"Excluding ID TD2 B at 101 reviews raised the product to {s['tta_mean']['joint']['omit'][0]:g} hits versus {s['tta_mean']['old']['omit'][0]:g} for the incumbent alone (S32b).\n")


if __name__=='__main__':
    evidence=read(HERE/'release_stats.json')
    probe=read(HERE/'probe_summary.json')
    matched(evidence)
    dense(probe)
    composition(probe)
    disjoint(evidence['disjoint'])
    recovered(read(HERE/'refit.json'))
    passports(probe['passport'])
    numeric_trace(probe)
    write('generated/probes.tex',main_probes(probe))
    write('supplementary/release_checks.tex',''.join(lines))
