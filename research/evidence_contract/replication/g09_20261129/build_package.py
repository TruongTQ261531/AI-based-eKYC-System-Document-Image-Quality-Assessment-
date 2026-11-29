"""Build a local-only G09 archive from a reviewed source commit and allowlist."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EC = 'research/evidence_contract'
CLOUD = f'{EC}/cloud_g01_g03'
BASE = '1b7d0cc55a5e96c8db57ffe903c9105ee3883f75'
G02 = f'{CLOUD}/public_recount.cjs'
G06 = f'{CLOUD}/test_g06_regression.cjs'
COMPAT = f'{EC}/human_gate/receipts/g04_5_20261128/compatibility.json'
BUILTINS = {
    'README.md': 'OPTIONAL_DOCUMENTATION',
    'REPRODUCTION_SCOPE.md': 'OPTIONAL_DOCUMENTATION',
    'verify_artifacts.py': 'REQUIRED_CODE',
    'reproduce.py': 'REQUIRED_CODE',
}
SENSITIVE = {
    'author_or_repository': r'Tong Quang Truong|TruongTQ261531|AI-based-eKYC-System-Document-Image-Quality-Assessment-',
    'organizer_absolute_path': r'[A-Za-z]:[\\/](?:Users|AppData|laptrinhcuatao|App)[\\/]|/(?:home|mnt/c/Users)/',
    'credential': r'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}',
    'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
    'reviewer_artifact': r'reviewer_intake_20\d{6}_|original_R0[23]|reviewer_[Rr]0[23]_phase',
}


def repo(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)+'\n').encode()


def span(source, start, stop):
    return source[source.index(start):source.index(stop)]


def recount_source(source, paths):
    def audit(start, stop, result):
        header = span(source, 'function audit(d){', '  for(const t of')
        return header + span(source, start, stop) + \
            f'\n  return {{checks:checks.length,failures,{result}}};\n}}\n'

    path_literals = json.dumps(paths)
    setup = ("const fs = require('node:fs');\n"
             f'const paths = {path_literals};\n'
             "const d = Object.fromEntries(Object.entries(paths).map(([k,p])=>[k,JSON.parse(fs.readFileSync(p,'utf8'))]));\n")
    d4 = audit('  for(const t of', '\n  for(const arm of ["checked_v2","mrz_metadata_asserted"]){',
               'matrices,unique_controls:unique.size,divergence_tier_pairs:differences')
    p5b = audit('  function wilson(', '  const p5={};', 'stages:p5b')
    return ('// G02 D4 and P5B excerpts in a standalone wrapper.\n' + setup +
            d4.replace('function audit(', 'function d4(') +
            p5b.replace('function audit(', 'function p5b(') +
            "const result={d4:d4(d),p5b:p5b(d)};\nconsole.log(JSON.stringify(result));\n"
            "if (result.d4.failures.length || result.p5b.failures.length) process.exitCode=1;\n").encode()


def regression_source(source):
    tests = re.findall(r'^test\("([^"]+)"[^\r\n]*\n.*?^\}\);', source, re.M | re.S)
    names = [n for n in tests if n.startswith(('G03 ', 'G03 module'))]
    if len(names) != 9:
        raise ValueError('Unexpected G06 synthetic test names')
    sections = [re.search(r'^test\("'+re.escape(n)+r'"[^\r\n]*\n.*?^\}\);', source, re.M|re.S)[0] for n in names]
    return ('// Synthetic G03 tests selected from the G06 regression harness.\n' +
            span(source, "const fs =", '// --- B1.') + '\n'.join(sections) + '\n' +
            source[source.index('// --- Summary ---'):]).encode()


def build():
    spec = json.loads((HERE/'allowlist.json').read_bytes())
    files, entries = {}, {}

    def add(path, raw, role, provenance, purpose, runtime):
        if path in files:
            raise ValueError(f'Duplicate path: {path}')
        files[path] = raw
        entries[path] = dict(sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                             classification=role, purpose=purpose, runtime=runtime,
                             provenance=provenance, source_commit=BASE if provenance['kind']!='g09' else None,
                             redistribution=('MIT; retain original notice' if role!='REQUIRED_PUBLIC_AGGREGATE'
                                             else 'Local candidate; aggregate/constructed rows; release review pending'))

    for role in ('license','required_code','required_test','required_synthetic_fixture'):
        for f in spec[role]:
            add(f, repo(f), 'REQUIRED_DEPENDENCY' if role=='license' else role.upper(),
                dict(kind='exact_blob', path=f), 'MIT notice' if role=='license' else
                'Runtime import closure and inputs for G03/G06/G03.5A/G07A', 'Node 22' if f.endswith('.cjs') else 'Python 3.11')
    for f,role in BUILTINS.items():
        add(f,(HERE/f).read_bytes(),role,dict(kind='g09'),'G09 integrity, replay or scope','Python 3.11')
    dep=f'{CLOUD}/g06_v2_ci_requirements.txt'
    for f in (dep, f'{EC}/oracle_reliability/workflow_requirements.txt'):
        add(f,repo(f),'REQUIRED_DEPENDENCY',dict(kind='exact_blob',path=f),'CPU test environment','Python 3.11')
    receipt=json.loads(repo(f'{CLOUD}/public_recount_receipt.json'))
    paths={}
    for name in spec['public_recount_keys']:
        original=receipt['source_blobs'][name]['path']
        safe=f'evidence/{name}.json'
        raw=repo(original)
        blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
        if blob!=receipt['source_blobs'][name]['git_blob_sha']:
            raise ValueError('G02 archive hash mismatch')
        paths[name]=safe
        add(safe,raw,'REQUIRED_PUBLIC_AGGREGATE',dict(kind='exact_blob',path=original),
            'D4 constructed rows or P5B archived summary checks','Node 22')
    source=json.loads(repo(COMPAT))
    compatibility=dict(enrolled=source['enrolled'],technical=source['groups']['technical'])
    add('evidence/compatibility.json',encode(compatibility),'REQUIRED_PUBLIC_AGGREGATE',
        dict(kind='aggregate_projection',path=COMPAT),'G04.5 archived counts and cluster bounds','Python 3.11')
    add('recount_subset.cjs',recount_source(repo(G02).decode(),paths),'REQUIRED_CODE',
        dict(kind='selected_checks',path=G02),'G02 D4 and P5B excerpts','Node 22')
    add(f'{CLOUD}/g06_synthetic_subset.cjs',regression_source(repo(G06).decode()),'REQUIRED_TEST',
        dict(kind='selected_checks',path=G06),'G06 legacy synthetic regression subset','Node 22')

    findings = {}
    for f,raw in files.items():
        content=raw.decode('utf-8')
        matches=[k for k,p in SENSITIVE.items() if re.search(p,f+'\n'+content,re.I)]
        if f=='LICENSE' and matches==['author_or_repository']:
            findings[f]=matches
        elif matches:
            raise ValueError(f'Unresolved scan findings in {f}: {matches}')
    inventory=dict(schema='g09-internal-inventory/1',baseline=BASE,entries=entries,
                   excluded=spec['excluded'],allowed_findings=findings)
    anonymous={f:{k:v for k,v in e.items() if k not in ('source_commit','provenance')} for f,e in entries.items()}
    files['ARTIFACT_MANIFEST.json']=encode(dict(schema='g09-payload/1',entries=anonymous))
    return files, inventory


def main():
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path)
    p.add_argument('inventory',type=Path)
    args=p.parse_args()
    files, index=build()
    with ZipFile(args.archive,'x') as archive:
        for f,payload in sorted(files.items()):
            info=ZipInfo(f,(2026,11,29,0,0,0))
            info.external_attr=0o100644<<16
            archive.writestr(info,payload,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(args.archive) as archive:
        if set(archive.namelist()) != set(files) or len(archive.infolist()) != len(files) or archive.testzip():
            raise ValueError('Archive verification failed')
    payload=args.archive.read_bytes()
    index['archive']=dict(bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest(),entries=len(files))
    with args.inventory.open('xb') as f:
        f.write(encode(index))
    print(json.dumps(index['archive']))


if __name__=='__main__':
    main()
