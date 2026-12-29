"""Validate the final operator return and reconstruct historical controls for S28."""
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile
import argparse
import gzip
import json
import math
import numpy as np
from scipy.stats import rankdata

import audit_geometry as prior
from audit_return import sha

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results/crop_replay.json'
SUMMARY = ROOT/'results/crop_comparison.json'
ARCHIVE = 'b708ca4a0e6829fd4f8c7e7dd124a87de6e65c00092b6547a36c653cde557d5d'
PAYLOAD = '592de7f6011048eb95a181885294cbf9e74f6634a4db9e1e7e9327c7ffe5e397'
SCORES = 'e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc'
SIGNALS = {'conf','t4','entropy','gini','margin','minimum'}


def audit(path):
    if not __debug__ or sha(path.read_bytes())!=ARCHIVE:
        raise ValueError('Expected the pinned crop replay ZIP, not the geometry-only ZIP')
    with ZipFile(path) as z:
        assert z.namelist()==['receipt.json','SHA256'] and z.testzip() is None
        raw = z.read('receipt.json')
        assert sha(raw)==PAYLOAD and z.read('SHA256')==(PAYLOAD+'  receipt.json\n').encode()
    source = json.loads(raw)
    assert source['environment']==prior.VERSIONS and source['missing_or_ambiguous']==[]
    assert source['pinned_assets']==dict.fromkeys(['latin_PP-OCRv5_rec_mobile.onnx','v6_rec.onnx','v6_rec.yml'],True)
    output = {k:source[k] for k in (*prior.COMMON,'geometry_preflight','geometry','runner_sha256')}
    output.update(archive_sha256=ARCHIVE,payload_sha256=PAYLOAD,previous_payload_sha256=prior.PAYLOAD,
                  private_model_digests_matched=3,runtime_versions_checked=True)
    check(output)
    return output


def transitions(n,old_errors,new_errors,regressions):
    # The first letter denotes v5 correctness. EE includes wrong agreements.
    cells = dict(CE=regressions,EE=new_errors-regressions,EC=old_errors-new_errors+regressions,
                 CC=n-old_errors-regressions)
    assert all(type(v) is int and v>=0 for v in cells.values()) and sum(cells.values())==n
    return cells


def check(d):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    earlier = json.loads(prior.OUT.read_bytes())
    prior.check(earlier)
    assert (d['archive_sha256'],d['payload_sha256'])==(ARCHIVE,PAYLOAD)
    assert d['previous_payload_sha256']==earlier['payload_sha256']
    for k in (*prior.COMMON,'runner_sha256','private_model_digests_matched','runtime_versions_checked'):
        assert d[k]==earlier[k]
    assert d['geometry_preflight']==earlier['geometry']
    g = d['geometry']
    assert g['status']=='GEOMETRY_CHECKED' and g['recognition']=='CROP_REPLAY'
    c = g['counts']
    assert all(c[k]==v for k,v in earlier['geometry']['counts'].items())
    assert c['reads']==2*c['boxes']==3288
    assert (c['same_prediction'],c['same_correctness'],c['same_t4'])==(3276,3287,3182)
    assert all(c[reader+'_'+kind+'_on_v5_box']==0 for reader in ('v5','v6') for kind in ('gains','losses'))
    panels = g['comparison']
    assert set(panels)=={'all','shared_v6_box','common_v5_box','common_v6_box'}
    assert panels['common_v5_box']==panels['common_v6_box']==panels['shared_v6_box']
    for name,p in panels.items():
        n = p['n']
        assert n==(1644 if name=='all' else 1492)
        for rule in ('strict','fold'):
            s = p[rule]
            t = transitions(n,s['old']['errors'],s['new']['errors'],s['regressions'])
            q,k = s['disagreements'],s['reviews']
            assert t['CE']+t['EC']<=q<=n-t['CC'] and k==round(q/5)
            for side in ('old','new'):
                auc = s[side]['auc']
                assert set(auc)==SIGNALS and all(0<=x<=1 for x in auc.values())
            assert set(s['hits'])==SIGNALS|{'t2'}
            for hits in s['hits'].values():
                assert len(hits)==3 and all(0<=x<=min(k,t['CE']) for x in hits)
    assert all(math.isfinite(v) for v in c.values())


def archive_rows():
    name = 'reviewer_artifact_v11/data/deidentified_field_scores_v2.jsonl.gz'
    if (ROOT/'historical.zip').exists():
        with ZipFile(ROOT/'historical.zip') as z:
            raw = z.read(name)
    else:
        raw = (ROOT.parent/name).read_bytes()
    assert sha(raw)==SCORES
    fields = defaultdict(dict)
    for line in gzip.decompress(raw).splitlines():
        r = json.loads(line)
        engine = r['reader']
        if r['suite']=='M20-ALL' and engine in ('rapid_v5','pp_v6'):
            pair = fields[r['field_id']]
            assert engine not in pair
            pair[engine] = r
    assert len(fields)==1644
    for pair in fields.values():
        a,b = pair['rapid_v5'],pair['pp_v6']
        assert a['in_m20_shared']==b['in_m20_shared'] and a['cluster_id']==b['cluster_id']
        yield a,b


def historical(pairs):
    cells = Counter(''.join('EC'[int(r['is_correct'])] for r in pair) for pair in pairs)
    summary = dict(n=len(pairs),transitions=dict(cells),
                   disagreements=sum(a['pred_equiv_group']!=b['pred_equiv_group'] for a,b in pairs))
    for key,rows in zip(('old','new'),zip(*pairs)):
        y = np.array([r['is_correct'] for r in rows],bool)
        n = int(y.sum())
        def auc(scores):
            u = rankdata(scores)[y].sum()-n*(n+1)/2
            return round(float(u/(n*(len(rows)-n))),8)
        summary[key] = dict(errors=len(rows)-n,auc=dict(
            conf=auc([r['native_conf'] for r in rows]),
            t4=auc([0 if r['null_exact_fp'] else r['h_opt_t4'] for r in rows])))
    return summary


def reconcile(d):
    check(d)
    pairs = list(archive_rows())
    result = {}
    for name,subset in [('all',pairs),('shared_v6_box',[(a,b) for a,b in pairs if a['in_m20_shared']])]:
        old = historical(subset)
        replay = d['geometry']['comparison'][name]
        s = replay['strict']
        assert old['n']==replay['n']
        new = transitions(replay['n'],s['old']['errors'],s['new']['errors'],s['regressions'])
        delta = {k:new[k]-old['transitions'][k] for k in new}
        # Exactly one reader flag differs globally, hence no cancelling swaps
        # can be hidden inside these signed counts on the aligned panels.
        assert delta==dict(CC=-1,EC=1,CE=0,EE=0)
        assert old['disagreements']+1==s['disagreements']
        result[name] = dict(archive=old,replay_transitions=new,change=delta)
    result['evidence'] = dict(conditional_on='Same field keys and cache as the archived export',
        sole_flag_change='Shared CC to EC',regression_set_preserved=True,
        linked_crop_regressions_preserved=d['linkage']['groups']['hidden']['crop_CE'],
        case_level_t4_change_known=False,distinct_alternative_rectangles=None,
        detector_or_application_replayed=False)
    return result


def validate():
    d = json.loads(OUT.read_bytes())
    assert reconcile(d)==json.loads(SUMMARY.read_bytes())
    return d


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',nargs='?',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    if args.write and not args.archive:
        p.error('The exact private OCR return is required for writing')
    if args.archive:
        result = audit(args.archive)
        summary = reconcile(result)
        if args.write:
            OUT.write_text(json.dumps(result,indent=2)+'\n')
            SUMMARY.write_text(json.dumps(summary,indent=2)+'\n')
        assert result==json.loads(OUT.read_bytes())
    validate()
    print('Aggregate crop replay reconciled against both prior receipts and the historical scores.')
