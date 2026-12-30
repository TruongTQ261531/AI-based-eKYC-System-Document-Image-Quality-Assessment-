"""Consolidate completed single-lane numeric logs in a fresh directory."""
from pathlib import Path
import json,sys


def collect(folder,depth,dest):
    dest.mkdir(exist_ok=True)
    for path,name,count in [(folder/'runs.jsonl','serial_runs',12),(depth,'small_depth',476),
                            (folder/'host.json','serial_host',None)]:
        records=json.loads(path.read_bytes()) if not count else [json.loads(l) for l in path.read_text().splitlines()]
        if count and len(records)!=count:raise ValueError('Incomplete run')
        with (dest/(name+'.json')).open('x') as out:
            print(json.dumps(records,allow_nan=False,separators=(',',':')),file=out)


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))
