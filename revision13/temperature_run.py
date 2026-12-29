"""Replay S33 post hoc. Save summed probabilities, never tokens or model outputs."""
import json
import multiprocessing as mp
import sys
from pathlib import Path
import numpy as np
from common import HERE, photos, setup, prepare

TEMPERATURES = np.arange(2, 41)/4


def init(root):
    global engines
    engines = setup(root)


def partials(rec, crop):
    x = rec.resize_norm_img(crop, max(320/48, crop.shape[1]/crop.shape[0]))
    p = rec.session(x[None].astype('float32'))[0][0]
    ids = p.argmax(1)
    a = p[(ids != 0) & (ids != np.r_[-1, ids[:-1]])].astype(float)
    halves = []
    for t in TEMPERATURES:
        z = a ** (1/t)
        v = z.max(1)/z.sum(1)
        halves.append([v[:4].sum(), v[4:].sum()])
    return [max(1,len(a)), halves]


def row(args):
    i, crop, flags = args
    return [i, [None if empty else partials(engines[k], crop)
                for k,empty in enumerate(flags,1)]]


def run(root, dest, split):
    if split not in ("valid","test"): raise ValueError(split)
    prepare(root)
    dest.mkdir(exist_ok=True)
    with mp.get_context("spawn").Pool(3, init, (root,)) as pool:
        frozen = json.loads((HERE/(split+'.json')).read_bytes())
        def tasks():
            for i, ((record, crop), original) in enumerate(zip(photos(root,split), frozen, strict=True)):
                assert i == original['i'] == record['unit']
                yield i,crop,[r['empty'] for r in original['r'][1:]]
        with (dest/(split+'.jsonl')).open('x') as f:
            for i, values in pool.imap(row, tasks(), chunksize=4):
                print(json.dumps([i,values],allow_nan=False,separators=(',',':')),file=f)
                if i % 100 == 99:
                    f.flush()
                    print(split,i+1,flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
