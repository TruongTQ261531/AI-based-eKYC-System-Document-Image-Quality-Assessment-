"""Resumable, uncredentialed range downloads for QuickSign DocXPand-25k v1.0.0.

Run in a private cache. The full release is 18,342,075,661 bytes.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

sizes = [1572864000]*11 + [1040571661]
BLOCK = 64 * 1024**2
BASE = 'https://github.com/QuickSign/docxpand/releases/download/v1.0.0/DocXPand-25k.tar.gz.'


def get(pair):
    i,start = pair
    stop = min(sizes[i],start+BLOCK)
    dest = Path(f'part.{i:02}.{start:010}')
    if dest.exists() and dest.stat().st_size==stop-start:
        return
    tmp = Path(str(dest)+'.tmp')
    subprocess.run(['curl','-q','--max-time','150','--retry','4','-fsSL',
                    '-r',f'{start}-{stop-1}',BASE+str(i).zfill(2),'-o',str(tmp)],check=True)
    if tmp.stat().st_size != stop-start:
        raise ValueError(f'Unexpected byte count for {tmp}')
    tmp.replace(dest)
    print(dest,flush=True)


if __name__=='__main__':
    parts = [(i,x) for i,size in enumerate(sizes) for x in range(0,size,BLOCK)]
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(get,parts))
