import json,sys,os
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
from valid import HERE, BASE, sha
import run,cv2,numpy as np
from run import core
import analyze,live
import valid

def photos(root,split='test'):
    if split=='test':
        rows=run.roster(root/'test.json')
        folder='front'
        pins=BASE/'images.json'
    else:
        rows=valid.roster(root)
        folder='valid'
        pins=HERE/'valid_pins.json'
    for row,h in zip(rows,json.loads(pins.read_bytes()),strict=True):
        b=(root/folder/("%04d.jpg"%row['unit'])).read_bytes()
        assert sha(b)==h
        im=cv2.imdecode(np.frombuffer(b,np.uint8),129)
        yield row,run.rectify(im,row['position'],.14)[0]

def prepare(root):
    run.prepare(root)
    import yaml
    for suffix,pin in [('onnx','5435fd747c9e0efe15a96d0b378d5bd157e9492ed8fd80edf08f30d02fa24634'),('yml','ab078671bb49f06228eadccd34f1bb501e157f7a047095ffb943ba81512c77d1')]:
        b=(root/('inference.'+suffix)).read_bytes()
        assert sha(b)==pin
    keys=yaml.safe_load(b)['PostProcess']['character_dict']
    (root/'small.txt').write_bytes(('\n'.join(keys)+'\n').encode())

def setup(root):
    run.setup(root)
    small=run.RapidOCR(rec_model_path=str(root/'inference.onnx'),rec_keys_path=str(root/'small.txt'),
        intra_op_num_threads=1,inter_op_num_threads=1,rec_batch_num=1,rec_img_shape=[3,48,320])
    return [e.text_rec for e in (run.control[1],run.engines[0],small,run.engines[1])]
