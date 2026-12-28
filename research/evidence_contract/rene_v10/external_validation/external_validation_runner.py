"""Author-side extension of the immutable v9 runner. All data remain private."""
import argparse
import json
from pathlib import Path
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from research.evidence_contract.rene_v9.external_validation import external_validation_runner as parent
from research.evidence_contract.rene_followup.analysis import require, digest, export
from research.evidence_contract.rene_followup.cohort import audit, fingerprint, seal, verify, check_name

def check_protocol():
    manifest=json.loads((HERE/'external_validation_manifest.json').read_bytes())
    require(parent.check_protocol()==manifest['parent_protocol_sha256'], 'parent protocol changed')
    require(digest(parent.__file__)==manifest['parent_runner_sha256'], 'parent code changed')
    for name,expected in manifest['locked_files'].items():
        require(digest(HERE/name)==expected, 'v10 lock changed: '+name)
    return digest(HERE/'external_validation_manifest.json')

def private(name):
    path=parent.private(name)
    require(not any((d/'.git').exists() for d in [path,*path.parents]), 'choose non-repository path')
    return path

def check_sampling(root,frames):
    rights=json.loads((root/'rights.json').read_bytes())
    for key in ('source','version','license','review_record'):
        require(isinstance(rights.get(key),str) and rights[key].strip(), 'missing '+key)
    for key in ('research_authorized','aggregate_release_authorized',
                'identity_aliases_reviewed','all_exclusions_logged'):
        require(rights.get(key) is True,'missing attestation: '+key)
    winners={}
    seen=set()
    for line in (root/'sampling.jsonl').read_bytes().splitlines():
        row=json.loads(line)
        frame=check_name(row['frame'])
        clip=check_name(row['clip'])
        require(frame not in seen, 'duplicate frame')
        seen.add(frame)
        require(re.fullmatch('[0-9a-f]{64}',row['sha256']), 'invalid digest')
        require(type(row['eligible']) is bool, 'invalid eligibility')
        if not row['eligible']:
            require(isinstance(row.get('reason'),str) and row['reason'].strip(), 'unexplained exclusion')
            continue
        key=row['sha256'],frame
        winners[clip]=min(key,winners.get(clip,key))
    require(winners and len(winners)==len(frames) and winners=={
        x['clip']:(x['sha256'],x['frame']) for x in frames}, 'sampling mismatch')
    return {f:digest(root/f) for f in ('rights.json','sampling.jsonl')}

def claim(work,receipt):
    with (work/'STARTED').open('x') as marker:
        marker.write(receipt)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['verify','audit','lock','run'])
    for name in ('input','assets','work'):
        parser.add_argument('--'+name,type=private)
    parser.add_argument('--receipt')
    args=parser.parse_args()
    protocol=check_protocol()
    if args.action=='verify':
        print('Verified v10 manifest and parent protocol',protocol)
        return
    parent.cv2.setNumThreads(1)
    root,assets,work=args.input,args.assets,args.work
    require(root and root.is_dir(),'missing private input')
    if args.action!='audit':
        require(assets and work and assets.is_dir(),'missing assets or work')
    def load():
        frames,info=audit(root) if args.action=='audit' else fingerprint(root,assets)
        require(info['scope']=='new_templates','prior templates prohibited')
        info['custody']=check_sampling(root,frames)
        require(parent.check_population(root,frames)==info['fields'],'incomplete crops')
        info.update(protocol=check_protocol(),attestations=digest(root/'independence.json'),
                    prior=digest(root/'prior_crops.sha256'))
        require(info['protocol']==protocol,'changed protocol')
        if args.action!='audit':
            require(info['python'].startswith('3.12.'),'Python version')
            for line in (HERE.parents[1]/'rene_followup/requirements.txt').read_text().splitlines():
                if '==' in line:
                    name,version=line.split('==')
                    from importlib.metadata import version as installed
                    require(installed(name)==version,'environment mismatch: '+name)
        return frames,info

    frames,info=load()
    if args.action=='audit':
        print(info['templates'],'templates,',info['fields'],'fields audited')
        return
    lock=work/'lock.json'
    if args.action=='lock':
        work.mkdir(mode=0o700,parents=True,exist_ok=False)
        print(seal(lock,info))
        return
    verify(lock,args.receipt,info)
    claim(work,args.receipt)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        results=parent.evaluate(root,frames,parent.engines(assets,Path(tmp)))
    verify(lock,args.receipt,load()[1])
    export(work,'external_validation_results',[results['triage']],
           dict(study=results,protocol=protocol,receipt=args.receipt,versions=info['versions'],
                documents=info['documents'],frames=info['frames']))
    seal(work/'COMPLETE.json',{f.name:digest(f) for f in work.glob('external_validation_results.*')})

if __name__=='__main__':
    main()
