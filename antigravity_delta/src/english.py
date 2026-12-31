"""English controls on paired ASCII-only ground truths. Separate from mixed-script export."""
from width import *
import ctypes as C,ctypes.util,math
def tess():
    lib=C.CDLL(ctypes.util.find_library('tesseract'))
    P,I=C.c_void_p,C.c_int
    def method(key,rest,*args):
        fn=getattr(lib,'TessBaseAPI'+key)
        fn.restype=rest;fn.argtypes=list(args)
        return fn
    lib.TessVersion.restype=C.c_char_p
    assert lib.TessVersion()==b'5.5.0'
    api=method('Create',P)()
    assert method('Init3',I,P,C.c_char_p,C.c_char_p)(api,None,b'eng')==0
    method('SetPageSegMode',None,P,I)(api,7)
    image=method('SetImage',None,P,P,I,I,I,I)
    text=method('GetUTF8Text',P,P)
    clear=method('Clear',None,P)
    conf=method('MeanTextConf',I,P)
    lib.TessDeleteText.argtypes=[P];lib.TessDeleteText.restype=None
    def one(im):
        h,w=im.shape[:2]
        if h<32:im=cv2.resize(im,(min(900,max(8,int(w*32/h))),32),interpolation=cv2.INTER_CUBIC)
        elif w>900:im=cv2.resize(im,(900,max(16,int(h*900/w))),interpolation=cv2.INTER_AREA)
        g=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)
        image(api,g.ctypes.data,g.shape[1],g.shape[0],3,g.strides[0])
        p=text(api)
        if not p:raise RuntimeError('Tesseract failed')
        word=core.norm_text(C.string_at(p).decode())
        c=conf(api)/100
        lib.TessDeleteText(p);clear(api)
        return word,c if word else 0.
    return one
def easy(root):
    import easyocr,torch
    assert sha(root/'english_g2.pth')=='e2272681d9d67a04e2dff396b6e95077bc19001f8f6d3593c307b9852e1c29e8'
    torch.set_num_threads(1)
    reader=easyocr.Reader(['en'],gpu=False,detector=False,model_storage_directory=str(root),download_enabled=False,verbose=False,quantize=False)
    def one(im):
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        res=reader.recognize(g,decoder='greedy',batch_size=1,contrast_ths=0,workers=0)
        assert len(res)==1
        _,s,c=res[0]
        return core.norm_text(s),float(c) if math.isfinite(c) and core.norm_text(s) else 0.
    return one,reader
def compute(read,im,d=4):
    def batch(xs):return [read(x) for x in xs]
    s,c=read(im)
    if not d:return s,c,None,1
    null=batch([core.make_null_canvas(im)])
    raw=core.ab_codh_batch([im],batch,n_steps=d,base_outputs=[(s,c)])
    return s,c,float(core.null_anchor_scores([s],null,raw['h_opt'])[0][0]),int(raw['probes_per_field'])+2
def main(root,cache,dest):
    cv2.setNumThreads(1)
    readers=[easy(dest)[0],tess()]
    f=dest/'en.jsonl'
    n=len(f.read_text().splitlines()) if f.exists() else 0
    with f.open('a') as out:
        for i,(r,im) in enumerate(chain(mid(cache),photos(root))):
            if i<n:continue
            raw=r['truth']
            vals=[]
            if raw.isascii() and raw.isprintable():
                for reader in readers:
                    s,c,t,_=compute(reader,im)
                    vals.append([int(s==core.norm_text(raw)),c,t])
            print(json.dumps(vals,allow_nan=False),file=out,flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
