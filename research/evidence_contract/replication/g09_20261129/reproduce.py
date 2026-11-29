"""Run only the published package procedures. Write receipts outside the package."""
import argparse
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
from time import monotonic

from verify_artifacts import ROOT, verify

EC = 'research/evidence_contract'
CLOUD = f'{EC}/cloud_g01_g03'
MODULE = 'research.evidence_contract.cloud_g01_g03'
PY = ['python', '-B', '-X', 'utf8']


def parse_result(name, console):
    if name=='D4_P5B':
        data=json.loads(console)
        d4,p5b=data['d4'],data['p5b']
        if (d4['failures'] or p5b['failures'] or d4['checks']!=9 or p5b['checks']!=194
                or d4['unique_controls']!=8 or d4['divergence_tier_pairs']!=16):
            raise ValueError('Archived recount failed')
        return data
    if name in ('G03_V1','G06_SYNTHETIC_SUBSET'):
        actual=json.loads(console)
        if len(actual['passed'])!=(43 if name=='G03_V1' else 9) or actual['failed']:
            raise ValueError('Node checks failed')
        if name=='G03_V1':
            pinned=json.loads((ROOT/CLOUD/'fixture_receipt.json').read_bytes())
            if actual['fixture_summary']!=pinned['fixture_summary']:
                raise ValueError('V1 receipt mismatch')
        return dict(passed=len(actual['passed']), failed=0)
    if name=='G03_V2':
        if not re.search(r'Ran 17 tests',console) or 'OK' not in console.splitlines():
            raise ValueError('V2 unittest count')
        return dict(passed=17)
    if name=='G03_V2_DIFFERENTIAL':
        record=json.loads(console)
        if record['discrepancies'] or (record['panels'],record['metric_values'],record['all_scalar_values'])!=(128,2688,12032):
            raise ValueError('Differential mismatch')
        return record
    if name=='G03_V2_CHECKSUM':
        record=json.loads(console)
        if not record['node_executed'] or record['python']['checksum']!='b3b46e04':
            raise ValueError('Historical differential mismatch')
        return record
    expected=29 if name=='G07A' else 64
    if not re.search(rf'\b{expected} passed\b',console) or re.search(r'\d+ (?:failed|errors?|skipped)',console):
        raise ValueError('Pytest count or outcome')
    subtests=re.search(r'(\d+) subtests passed',console)
    return dict(passed=expected,subtests=int(subtests[1]) if subtests else 0)


def run(name, command):
    start=monotonic()
    env={k:v for k,v in os.environ.items() if k.upper() not in {'PYTHONPATH','PYTHONHOME','NODE_PATH','NODE_OPTIONS'}}
    env['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
    try:
        proc=subprocess.run([sys.executable,*command[1:]] if command[0]=='python' else command,
                            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            encoding='utf-8', errors='replace', timeout=180)
        record=dict(command=command,exit_code=proc.returncode,seconds=round(monotonic()-start,3))
        if proc.returncode:
            raise ValueError('Command returned a nonzero exit status')
        return dict(record,status='PASS',result=parse_result(name,proc.stdout))
    except (OSError, subprocess.TimeoutExpired):
        return dict(command=command,status='FAIL',reason='Runtime not available or command timed out')
    except (ValueError,KeyError) as error:
        print(proc.stdout,file=sys.stderr)
        return dict(record,status='FAIL',reason=str(error))


def compatibility():
    data=json.loads((ROOT/'evidence/compatibility.json').read_bytes())
    technical=data['technical']
    valid=(data['enrolled']==dict(candidates=37,physical_ids=18)
        and sum(x['candidates'] for x in technical.values())==37
        and all(0<=x['physical_ids']<=min(18,x['candidates']) for x in technical.values())
        and technical['STRUCTURALLY_COMPATIBLE']==dict(candidates=0,physical_ids=0)
        and technical['UNSUPPORTED_PRECISION']==dict(candidates=26,physical_ids=16)
        and technical['UNSUPPORTED_SOURCE_SLOT']==dict(candidates=11,physical_ids=11))
    return dict(status='PASS' if valid else 'FAIL',result=data,scope='ARCHIVED_AGGREGATE_ONLY')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--receipt',type=Path,required=True)
    dest=parser.parse_args().receipt.resolve()
    if dest.is_relative_to(ROOT):
        parser.error('Place the receipt outside the integrity-checked directory')
    results=dict(INTEGRITY=verify(), G02_FULL=dict(status='NOT_AVAILABLE',reason='Human-related or out-of-scope inputs excluded'),
                 G06_FULL_LEGACY=dict(status='NOT_AVAILABLE',reason='Full G02 inputs and historical receipt excluded'),
                 D4_EVALUATOR=dict(status='SKIPPED',reason='Saved rows only'),
                 P5B_REGENERATION=dict(status='SKIPPED',reason='Archived summaries only'),
                 G04_5_PIXEL_AUDIT=dict(status='NOT_AVAILABLE',reason='Restricted images and mappings excluded'),
                 EMPIRICAL_C2=dict(status='NOT_AVAILABLE',reason='No cleared real evaluation'))
    runtime=dict(python=platform.python_version(),system=platform.system(),release=platform.release())
    if results['INTEGRITY']['status']=='PASS':
        try:
            runtime['node']=subprocess.check_output(['node','--version'],text=True).strip()
            runtime['dependencies']={k:version(k) for k in
                                      ('pytest','numpy','Pillow','opencv-python-headless','cryptography')}
            if sys.version_info[:2]!=(3,11) or not runtime['node'].startswith('v22.'):
                results['RUNTIME']=dict(status='FAIL',reason='Expected Python 3.11 and Node 22')
        except (OSError, subprocess.CalledProcessError, PackageNotFoundError) as error:
            results['RUNTIME']=dict(status='FAIL',reason=type(error).__name__)
    if not any(r['status']=='FAIL' for r in results.values()):
        pytest=[*PY,'-m','pytest','--import-mode=importlib','-p','no:cacheprovider','-q']
        commands={
            'D4_P5B':['node','recount_subset.cjs'],
            'G03_V1':['node',f'{CLOUD}/test_c2_37_fixture.cjs'],
            'G06_SYNTHETIC_SUBSET':['node',f'{CLOUD}/g06_synthetic_subset.cjs'],
            'G03_V2':[*PY,'-m','unittest',f'{MODULE}.test_c2_37_fixture_v2'],
            'G03_V2_CHECKSUM':[*PY,'-m',f'{MODULE}.differential_v2'],
            'G03_V2_DIFFERENTIAL':[*PY,'-m',f'{MODULE}.g06_metric_replay'],
            'G03_5A_AND_G06_V2':[*pytest,f'{EC}/tests/test_g03_5a_integration.py',
                                f'{EC}/tests/test_g04_5_compatibility.py',f'{CLOUD}/test_g06_metric_replay.py'],
            'G07A':[*pytest,f'{EC}/tests/test_g07a_preflight.py'],
        }
        results.update({name:run(name,cmd) for name,cmd in commands.items()})
        results['G04_5_AGGREGATE']=compatibility()
    success=not any(r['status']=='FAIL' for r in results.values())
    with dest.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(dict(schema='g09-reproduction/1',runtime=runtime,operations=results,
                       status='PASS' if success else 'FAIL'),f,indent=2)
        f.write('\n')
    for name,r in results.items():
        print(name,r['status'])
    return int(not success)


if __name__=='__main__':
    sys.exit(main())
