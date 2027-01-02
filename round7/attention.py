"""Private DocXPand replay. Only paired equality flags leave the worker."""
from pathlib import Path
import sys, json, hashlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2
import onnx
import onnxruntime as ort

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'revision13'))
from common import photos, run, core


def modified(path):
    model=onnx.load(path)
    graph=model.graph
    graph.input.append(onnx.helper.make_tensor_value_info("tail_bias",onnx.TensorProto.FLOAT,[1,1,1,"tokens"]))
    nodes=[]
    for node in graph.node:
        if node.name in ("Softmax.0","Softmax.1"):
            assert node.op_type=="Softmax" and node.attribute[0].i==3
            biased=node.name+"_biased"
            nodes.append(onnx.helper.make_node("Add",[node.input[0],"tail_bias"],[biased]))
            node.input[0]=biased
        nodes.append(node)
    assert len(nodes)==len(graph.node)+2
    del graph.node[:]
    graph.node.extend(nodes)
    onnx.checker.check_model(model)
    return model.SerializeToString()


def init(root):
    global model,decoder,rows
    cv2.setNumThreads(1)
    path=root/'med.onnx'
    pins=json.loads((ROOT/'antigravity_delta/data/models.json').read_text())['M']
    for p,key in [(path,'sha256'),(root/'keys.txt','keys_sha256')]:
        assert hashlib.sha256(p.read_bytes()).hexdigest()==pins[key]
    decoder=run.RapidOCR(rec_model_path=str(path),rec_keys_path=str(root/'keys.txt'),
                         intra_op_num_threads=1,inter_op_num_threads=1,rec_batch_num=1).text_rec
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=opts.inter_op_num_threads=1
    model=ort.InferenceSession(modified(path),opts,providers=['CPUExecutionProvider'])
    rows=[json.loads(x)[2][3] for x in (ROOT/'antigravity_delta/data/width.jsonl').read_text().splitlines()][96:]
    assert len(rows)==1800


def one(args):
    i,im=args
    x,y=(decoder.resize_norm_img(im,w/48)[None] for w in (320,480))
    assert np.array_equal(x,y[:,:,:,:320]) and not y[:,:,:,320:].any()
    def output(t,mask=False):
        length=t.shape[-1]//8
        bias=np.zeros((1,1,1,length),np.float32)
        if mask:
            bias[:,:,:,40:]=-10000
        values=model.run(None,{model.get_inputs()[0].name:t,'tail_bias':bias})[0]
        assert values.shape==(1,length,18710)
        return values
    def decode(out):
        (text,c),=decoder.postprocess_op(out)
        return core.norm_text(text),float(c) if core.norm_text(text) else 0.
    base,wide,masked=output(x),output(y),output(y,True)
    a,ca=decode(base)
    b,cb=decode(wide)
    c,_=decode(masked)
    short,_=decode(wide[:,:40])
    mshort,_=decode(masked[:,:40])
    z=rows[i]
    assert int(a!=b)==z[1] and abs(ca-z[4])<2e-6 and abs(cb-z[6])<2e-6, i
    return [int(v) for v in (a!=b,a!=c,b!=c,a!=short,short!=b,a!=mshort)]


if __name__=="__main__":
    import multiprocessing as mp
    assert __debug__ and cv2.__version__=='4.11.0' and ort.__version__=='1.22.1'
    folder,out=map(Path,sys.argv[1:3])
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(3,initializer=init,initargs=(folder,),mp_context=mp.get_context('spawn')) as pool:
        jobs=((i,crop) for i,(_,crop) in enumerate(photos(folder)))
        with out.open("x") as f:
            for n,row in enumerate(pool.map(one,jobs),1):
                print(json.dumps(row),file=f,flush=True)
                if n%100==0: print(n,flush=True)
    assert n==1800
