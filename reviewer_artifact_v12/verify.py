"""Verify from an extracted reviewer archive. No network or credentials."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
PREVIOUS = 'baba0989c9a09a95df9529af4103a91027a376b83599dfe801659e11cb93afba'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    from analyze import doc,midv
    from audit_return import check,OUT
    check(json.loads(OUT.read_bytes()))
    import audit_geometry
    audit_geometry.check(json.loads(audit_geometry.OUT.read_bytes()))
    for script in ['tables.py','replay_table.py']:
        subprocess.run([sys.executable,'-B',script],cwd=ROOT,check=True)
    inputs = json.loads((ROOT/'images.json').read_bytes())
    assert len(set(inputs))==len(inputs)==1800
    result = ROOT/'results'
    exposure = json.loads((result/'exposure.json').read_bytes())
    assert exposure['test']['shared_with_either']==dict(document=0,file=0,number=0,scene=1472,template=9)
    for task,method in [('doc',doc),('midv',midv)]:
        data = json.loads((result/(task+'_scores.json')).read_bytes())
        report = method(data)
        assert report==json.loads((result/(task+'_summary.json')).read_bytes())
        if task=='doc':
            assert (report['total']['ok']['n'],report['distinct_scenes'])==(1800,1568)
            assert all(set(i)<=set(['unit','template','outside','scene','primary','other','narrow','detector']) for i in data)
            assert all(all(k not in s for k in ('truth','pred','text','name','filename')) for i in data
                       for s in (i['primary'],i['primary']['old'],i['primary']['new']))
            assert report['queue']['calls']['exact_weights']
            native = json.loads((result/'wrapper.json').read_bytes())
            assert native['scores_compared']==3600 and native['identical_flags_and_confidence']
            assert max(native['max_absolute_probability_sum_residual'])<=.0001
            live = json.loads((result/'live_check.json').read_bytes())
            pick = {}
            for r in data:
                if r['primary']['disagree']:
                    pick.setdefault(r['template'],r['unit'])
            assert live['units']==list(pick.values()) and live['same_weights']
            from analyze import review
            check = review([data[j]['primary'] for j in live['units']])
            assert live['reviews']==check['reviews']
            for policy in ('full','progressive'):
                assert check['calls'][policy]==live[policy+'_extra_calls']
            entire = json.loads((result/'live_all.json').read_bytes())
            queue = report['queue']
            assert entire['units']==[r['unit'] for r in data if r['primary']['disagree']]
            assert len(entire['units'])==queue['n'] and entire['reviews']==queue['reviews']
            assert entire['software_test_only'] and entire['same_weights']
            from analyze import engine_cost
            assert queue['calls']['full']==entire['full_extra_calls']
            for receipt in (live,entire):
                costs = engine_cost([data[j]['primary'] for j in receipt['units']],receipt['reviews'])
                assert costs==receipt['progressive_extra_calls']
                assert sum(costs)<sum(receipt['full_extra_calls'])
        else:
            assert [r['unit'] for r in data if r['split']=='test' and not all(r['ok'])]==[13,16]
    print('Verified input roster, complete denominators, score summaries and scheduler fixture.',flush=True)


def run(new,build):
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        sha,name = line.split('  ')
        path = (ROOT/name).resolve()
        assert path.is_relative_to(ROOT) and digest(path)==sha
    assert digest(ROOT/'historical.zip')==PREVIOUS
    import audit_return, audit_geometry
    for version, audit in [(11,audit_return),(12,audit_geometry)]:
        assert digest(ROOT/'operator_sources'/f'desktop{version}.py')==audit.RUNNER
    validate()
    subprocess.run([sys.executable,'-B','tests.py'],cwd=ROOT,check=True)
    if not new:
        with tempfile.TemporaryDirectory() as tmp:
            with ZipFile(ROOT/'historical.zip') as z:
                assert z.testzip() is None
                z.extractall(tmp)
            subprocess.run([sys.executable,'-B','reproduce_all.py']+(['--build'] if build else []),
                           cwd=Path(tmp)/'reviewer_artifact_v11',check=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p = argparse.ArgumentParser()
    p.add_argument('--new-only',action='store_true')
    p.add_argument('--build',action='store_true')
    a = p.parse_args()
    run(a.new_only,a.build)
