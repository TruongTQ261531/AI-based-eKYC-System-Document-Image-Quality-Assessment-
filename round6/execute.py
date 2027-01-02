"""Two stages: lock all annotated inputs first, then score in a fresh invocation."""
import json,sys,platform,time
from pathlib import Path
from collections import Counter
import numpy as np
import cv2
from cord import collect,sha

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"reviewer_artifact_v12"))
import run
import onnxruntime,importlib.metadata


def engines(cache):
    pins=json.loads((ROOT/"antigravity_delta/data/models.json").read_bytes())
    models=[]
    cv2.setNumThreads(1)
    for code,name in [("S","inference.onnx"),("M","med.onnx")]:
        pin=pins[code]
        assert sha((cache/name).read_bytes())==pin["sha256"]
        assert sha((cache/"keys.txt").read_bytes())==pin["keys_sha256"]
        model=run.RapidOCR(rec_model_path=str(cache/name),rec_keys_path=str(cache/"keys.txt"),
                 intra_op_num_threads=1,inter_op_num_threads=1,rec_batch_num=1,rec_img_shape=[3,48,320]).text_rec
        words=model.postprocess_op.character
        assert sha(json.dumps(words,ensure_ascii=False,separators=(',',':')).encode())==pin["ordered_dictionary"]
        models.append(model)
    return models, set(words), {k:{i:pins[k][i] for i in ("sha256","keys_sha256","ordered_dictionary")} for k in ("S","M")}


def lock(records,meta,pins,adapter):
    chain=sha(json.dumps([(d,g,t,list(im.shape),sha(im.tobytes())) for d,g,t,im in records],
                         separators=(",",":")).encode())
    return dict(**meta,models=pins,roster_sha256=chain,eligible=len(records),
                represented=len(set(x[0] for x in records)),counts=dict(Counter(x[1] for x in records)),
                code={f.name:sha(f.read_bytes()) for f in [HERE/adapter,HERE/"execute.py",HERE/"cord.py",
                      Path(run.__file__),Path(run.core.__file__),HERE/"PROTOCOL.md"]},
                python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,
                ort=onnxruntime.__version__,rapidocr=importlib.metadata.version("rapidocr-onnxruntime"),
                threads=1,batch=1,provider="CPU",width=320,height=48)


def read(model,im):
    (raw,c),=model([im])[0]
    t=run.core.norm_text(raw)
    return t,dict(conf=float(c) if t else 0.)


def measure(records,models):
    for e in models:
        read(e,records[0][3])
    for doc,g,ref,im in records:
        wall,cpu=time.perf_counter(),time.process_time()
        (x,a),(y,b)=[read(m,im) for m in models]
        bw,bc=time.perf_counter()-wall,time.process_time()-cpu
        wall,cpu=time.perf_counter(),time.process_time()
        if x!=y:
            run.probe(models[0],im,x,a)
            run.probe(models[1],im,y,b)
        pw,pc=(time.perf_counter()-wall,time.process_time()-cpu) if x!=y else (0.,0.)
        yield [doc,g,int(x!=y),int(x==ref),int(y==ref),a["conf"],a.get("t4"),b.get("t4"),
               a.get("probes",0),b.get("probes",0),bw,bc,pw,pc]


def main():
    assert __debug__
    mode,cohort,data,cache,out=sys.argv[1:]
    out=Path(out)
    models,alpha,pins=engines(Path(cache))
    if cohort=="cord":
        records,meta=collect(Path(data),alpha)
    else:
        import identity
        assert cohort=="identity"
        records,meta=identity.collect(Path(data),alpha)
    snapshot=lock(records,meta,pins,cohort+".py")
    ledger=out/"lock.json"
    if mode=="lock":
        with ledger.open("x") as f:
            json.dump(snapshot,f,indent=2)
        print("LOCK",len(records),snapshot["counts"],snapshot["exclusions"])
        return
    assert mode=="measure" and snapshot==json.loads(ledger.read_bytes())
    print("MATCH",sha(ledger.read_bytes()),flush=True)
    with (out/"scores.jsonl").open("x") as stream:
        for i,row in enumerate(measure(records,models),1):
            print(json.dumps(row,allow_nan=False,separators=(",",":")),file=stream,flush=True)
            if i%100==0:
                print("completed",i,flush=True)
    print("DONE",i)


if __name__=="__main__":
    main()
