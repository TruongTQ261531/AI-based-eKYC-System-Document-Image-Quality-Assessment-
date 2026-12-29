"""How many singleton base tensors genuinely change width under the mixed batches?"""
from padding import midv,photos,Path,sys,json,np

def widths(crops):
    a=[max(320,int(48*(x.shape[1]/x.shape[0]))) for x in crops]
    np.random.default_rng(1313).shuffle(a)
    return np.asarray(a).reshape(-1,32).tolist()

if __name__=='__main__':
    root,cache=map(Path,sys.argv[1:])
    print(json.dumps(dict(doc=widths(im for r,im in photos(root) if r['unit']%200<32),midv=widths(midv(cache)))))
