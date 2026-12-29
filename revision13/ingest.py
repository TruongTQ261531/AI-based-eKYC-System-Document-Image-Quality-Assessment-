"""Collect complete JSONL logs. Run in a scratch copy before replaying the analysis."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def ingest(work,dest):
    dest.mkdir(exist_ok=True)
    for name,data in [('forced',dict(json.loads(row) for row in (work/'forced.jsonl').read_text().splitlines())),('widths',json.loads((work/'widths.json').read_bytes()))]:
        assert set(data)=={'doc','midv'}
        target=dest/(name+'.json')
        if target.exists():assert json.loads(target.read_bytes())==data
        else:target.write_text(json.dumps(data,allow_nan=False)+'\n')
    for name,n in [('schedule',12),('docpad',9),('midvpad',3),('batch',9),('test',1800),('valid',1800)]:
        raw=(work/(name+'.jsonl')).read_text().splitlines()
        assert len(raw)==n,name
        records=[json.loads(r) for r in raw]
        target=dest/(name+'.json')
        if target.exists(): assert json.loads(target.read_bytes())==records
        else:target.write_text(json.dumps(records,allow_nan=False,separators=(',',':'))+'\n')

if __name__=='__main__':
    ingest(Path(sys.argv[1]),Path(sys.argv[2]))
