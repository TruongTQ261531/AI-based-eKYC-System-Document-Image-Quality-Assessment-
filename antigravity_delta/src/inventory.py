"""Count serialized numeric parameters including folded constants. No training-size inference."""
from english import *
import struct,subprocess,tempfile,onnx,rapidocr_onnxruntime as rapid
def inspect(root,aux,tdata):
    readers=setup(root)
    weights=Path(rapid.__file__).parent/'models'
    items=[('4','Chinese + English',weights/'ch_PP-OCRv4_rec_infer.onnx'),('5','Latin',root/'v5.onnx'),('S','multilingual',root/'inference.onnx'),('M','multilingual',root/'med.onnx')]
    out={}
    def entry(k,path,language,count,words,kind):
        out[k]=dict(package=language,bytes=path.stat().st_size,sha256=sha(path),classes=len(words),parameters=int(count),method=kind,ordered_dictionary=hashlib.sha256(json.dumps(words,ensure_ascii=False,separators=(',',':')).encode()).hexdigest())
    for k,name,target in [('Tiny','tiny','e16e242de5937ad92609223f19bc2aff3727ee40b095f996907c24749bad251b'),('RapidM','medium','eef444829dbbe18d7fea59a3f6eb75647518d2b3a9568d27c92e42940204894b')]:
        p=aux/(name+'.onnx')
        assert sha(p)==target
        items.append((k,'multilingual',p))
        readers.append(run.RapidOCR(rec_model_path=str(p),intra_op_num_threads=1,inter_op_num_threads=1,rec_batch_num=1).text_rec)
    for (k,language,p),rec in zip(items,readers,strict=True):
        g=onnx.load(p).graph
        floats=lambda xs:sum(math.prod(t.dims) for t in xs if t.data_type in (1,10,11,16))
        a=floats(g.initializer)
        b=floats(attr.t for node in g.node if node.op_type=='Constant' for attr in node.attribute if attr.HasField('t'))
        words=rec.postprocess_op.character
        assert len(words)==rec.session(np.zeros((1,3,48,320),np.float32))[0].shape[-1]
        entry(k,p,language,a+b,words,'float initializer + Constant elements')
        out[k].update(initializer=a,constant=b)
        if k in ('S','M'):out[k].update(keys_sha256=sha(root/('small.txt' if k=='S' else 'keys.txt')),yaml_sha256=sha(root/('inference.yml' if k=='S' else 'med.yml')))
    assert len({out[k]['ordered_dictionary'] for k in ('M','S','RapidM')})==1
    _,reader=easy(aux)
    entry('Easy',aux/'english_g2.pth','English Gen2',sum(p.numel() for p in reader.recognizer.parameters()),['CTC blank',*reader.character],'torch parameters, float')
    with tempfile.TemporaryDirectory() as tmp:
        net=Path(tmp)/'eng.lstm'
        txt=Path(tmp)/'eng.lstm-unicharset'
        subprocess.run(['combine_tessdata','-e',tdata,net,txt],check=True,capture_output=True)
        buf=net.read_bytes()
        assert buf[5:11]==b'Series'
        classes,count=struct.unpack_from('<II',buf,21)
        assert classes==111 and count==160+4*48*65+4*96*145+4*96*193+4*192*289+111*193
        entry('Tess',tdata,'English fast 5.5.0',count,list(range(classes)),'LSTM serialized Series weights')
        rec=out['Tess']; del rec['ordered_dictionary']
        rec.update(lstm_sha256=sha(net),unicharset_sha256=sha(txt),unichars=int(txt.read_text().splitlines()[0]))
    return out
if __name__=='__main__':save(OUT/'models.json',inspect(*map(Path,sys.argv[1:])))
