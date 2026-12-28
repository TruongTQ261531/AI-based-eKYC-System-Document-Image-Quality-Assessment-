"""Compare a separate image replay against both the released trace and the report."""
import argparse
import json
from pathlib import Path
from analyze import HERE,doc,midv


def compare(root,mode):
    trace = mode+'_scores.json'
    summary = mode+'_summary.json'
    local = json.loads((root/trace).read_bytes())
    public = HERE/'results'
    out = (doc if mode=='doc' else midv)(local)
    if out!=json.loads((public/summary).read_bytes()):
        raise ValueError('Different counts, thresholds or ranking statistics. Preserve the local trace.')
    if local!=json.loads((public/trace).read_bytes()):
        raise ValueError('Summaries agree but scores differ. Check CPU and runtime versions.')
    if mode=='doc':
        for extra in ('exposure.json','live_check.json','live_all.json','wrapper.json'):
            if json.loads((root/extra).read_bytes())!=json.loads((public/extra).read_bytes()):
                raise ValueError('Mismatch in '+extra)
    print('Exact score and summary match for',mode)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=['doc','midv'])
    args = p.parse_args()
    compare(args.root,args.mode)
