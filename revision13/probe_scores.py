"""Numerical checks for matched-view comparisons and MRZ document-number controls."""
def canon(s):
    return ''.join(s.upper().split())


def check_digit(s):
    alphabet='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    if not 1<=len(s)<=9 or any(c not in alphabet+'<' for c in s):return None
    return sum((7,3,1)[j%3]*(0 if c=='<' else alphabet.index(c)) for j,c in enumerate(s))%10


def bisect_score(axis,steps):
    lo,hi,d=0,16,1.
    for _ in range(steps):
        i=(lo+hi)//2
        if axis[i-1]:
            hi,d=i,axis[i-1]
        else:
            lo=i
    return (lo+(hi-lo)*(1-d))/16


def recovery(axis):
    # A match after any mismatch disproves monotonicity of exact agreement.
    return any(x>0 and y==0 for x,y in zip(axis[:15],axis[1:16]))


def audit_reader(p,old):
    import numpy as np
    assert set(p)=={'axis','null','tta','warp','conf','fold','ok','checksum'}
    assert p['null'] in (0,1) and p['fold'] in (0,1) and p['ok']==old['ok']
    assert p['checksum'] in (None,0,1)
    assert abs(p['conf']-old['conf'])<1e-6
    axes=p['axis']
    gate=1-p['null']
    a=np.asarray(axes)
    assert a.shape==(3,18) and np.all((0<=a)&(a<=1))
    scores={'native':p['conf'],'entropy':1-old['entropy']}
    for depth in (2,4):
        key='T'+str(depth)
        scores[key]=gate*np.mean([bisect_score(row,depth) for row in axes])
        if key.lower() in old:
            assert abs(scores[key]-old[key.lower()])<1e-10,(key,scores[key],old[key.lower()])
    for key in ('tta','warp'):
        v=np.asarray(p[key])
        assert v.shape==(5,2) and np.all((0<=v)&(v<=1))
        scores[key+'_mean']=v[:,1].mean()
        scores[key+'_raw']=1-v[:,0].mean()
        scores[key+'_sim']=gate*scores[key+'_raw']
        scores[key+'_exact']=gate*np.mean(v[:,0]==0)
    for key,cols in [('grid6',[16,17]),('grid12',[3,7,11,15]),('grid48',list(range(16)))]:
        scores[key]=gate*np.mean(a[:,cols]==0)
    # Longest contiguous initial run of exact matches on the 1/16 grid.
    scores['prefix']=gate*np.cumprod(a[:,:16]==0,axis=1).mean()
    return scores,[recovery(row) for row in axes]
