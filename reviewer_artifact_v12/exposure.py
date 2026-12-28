"""Audit the publisher's splits without exporting synthetic field values."""
import gzip
import json
from pathlib import Path
import sys
import tarfile
from inputs import LABEL,HASH,Stream,sha


def keys(payload):
    cells = {k:set() for k in ('document','file','number','scene','template')}
    n = 0
    for row in json.loads(payload)['documents']:
        entry, = row['annotations']
        if not entry['template'].endswith('-front'):
            continue
        n += 1
        cells['document'].add(row['_id'].removesuffix('-front'))
        cells['file'].add(row['filename'])
        cells['number'].add(entry['fields']['front']['document_number']['value'])
        cells['scene'].add(entry['scene_image'])
        cells['template'].add(entry['template'])
    return n,cells


def audit(root):
    members = {LABEL.replace('_test.json','_'+s+'.json'):s for s in ('train','valid','test')}
    observed = {}
    report = {}
    with gzip.GzipFile(fileobj=Stream(root,wait=0),mode='rb') as gz:
        with tarfile.open(fileobj=gz,mode='r|',bufsize=2**20) as t:
            for info in t:
                if info.name in members:
                    b = t.extractfile(info).read()
                    key = members[info.name]
                    n,cells = keys(b)
                    observed[key] = cells
                    report[key] = dict(sha256=sha(b),fronts=n,unique={k:len(v) for k,v in cells.items()})
                    if len(observed)==3:
                        break
    assert report['test']['sha256']==HASH
    for s in ('train','valid'):
        report[s]['overlap_with_test'] = {k:len(v & observed['test'][k]) for k,v in observed[s].items()}
    report['test']['shared_with_either'] = {k:len(v & (observed['train'][k]|observed['valid'][k]))
                                           for k,v in observed['test'].items()}
    new = observed['test']['scene'] - observed['train']['scene'] - observed['valid']['scene']
    report['test']['test_only_scene_hashes'] = sorted(sha(str(s).encode()) for s in new)
    assert len(new)==96
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    (root/'exposure.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
