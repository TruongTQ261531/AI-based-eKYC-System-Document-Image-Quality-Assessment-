"""Import numeric partial sums from the two complete S33 inference logs."""
from pathlib import Path
import json
import sys


def collect(logs, destination):
    destination.mkdir(exist_ok=True,parents=True)
    for split in ('valid','test'):
        values = [json.loads(line) for line in (logs/(split+'.jsonl')).read_text().splitlines()]
        if [item[0] for item in values] != list(range(1800)):
            raise ValueError('Incomplete split: '+split)
        dest=destination/('s33_'+split+'.json')
        with dest.open('x') as stream:
            stream.write('[\n'+',\n'.join(json.dumps(v,separators=(',',':'),allow_nan=False)
                                        for v in values)+'\n]\n')


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))
