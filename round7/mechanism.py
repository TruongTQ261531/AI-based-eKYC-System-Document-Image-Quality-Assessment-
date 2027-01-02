"""Numeric replay for the two interventions in A3."""
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"antigravity_delta/data"


def read(p):
    return [json.loads(x) for x in p.read_bytes().splitlines()]


def matrix(name,ncols):
    a=np.array(read(HERE/(name+'.jsonl')))
    assert a.shape==(1800,ncols) and a.dtype.kind=='i' and (a>=0).all()
    return a


def evaluate():
    warp=matrix("warp",7)
    snap=matrix("snap",6)
    assert (warp[:,2]==warp[:,0]).all()
    assert (warp[:,6]<=warp[:,1]).all()
    raw=read(SOURCE/'warp.jsonl')[48:]
    assert np.array_equal(snap[:,5],[x[2] for x in raw])
    assert np.all(snap[:,0]>0) and np.all(snap[:,0]<=[x[1] for x in raw])
    assert np.all(snap[:,:5]<=snap[:,5:])
    assert np.all(warp[:,1]<=snap[:,0])
    assert np.all(warp[:,0]<=snap[:,5])
    att=matrix("attention",6)
    assert (att<=1).all()
    a,b,c,d,e,f=att.T
    assert np.array_equal(a,[r[2][3][1] for r in read(SOURCE/'width.jsonl')[96:]])
    assert all(not ((x!=y)&(z==0)).any() for x,y,z in [(a,b,c),(b,c,a),(a,c,b),(a,d,e)])
    return dict(projection=dict(zip(['sample_channels','changed','grid_old','grid_new',
                'continuous_old','continuous_new','both_match_changed'],warp.sum(0).tolist())),
                remap=dict(zip(['old_vs_new','old_vs_float','old_vs_snap','new_vs_float',
                'new_vs_snap','all_channels'],snap.sum(0).tolist())),
                crops_improved=int((snap[:,2]<snap[:,1]).sum()),
                attention=dict(original_flips=int(a.sum()),masked_flips=int(b.sum()),
                    mask_changes=int(c.sum()),restored=int((a*(1-b)).sum()),
                    introduced=int(((1-a)*b).sum()),different_again=int((a*b*c).sum()),
                    first40_flips=int(d.sum()),wide_suffix_changes=int(e.sum()),
                    masked_first40_flips=int(f.sum())))


if __name__=='__main__':
    text=json.dumps(evaluate(),indent=2)
    print(text)
    (HERE/'mechanisms.json').write_text(text+'\n')
