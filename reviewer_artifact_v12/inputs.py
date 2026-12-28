"""Extract only published test fronts into a private directory. Never extract by archive path."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import time

from chunks import sizes

LABEL = 'DocXPand-25k/labels/splits/text_fields_recognition/DocXPand-25k_test.json'
HASH = '9d17ad768dff36aa3ed390ec489eeacd2acb5525d71588cf35062545d1fa919c'
OLD = 'https://raw.githubusercontent.com/317808887/pingyitong/0843554d49164a49930b8095cb46902cc1c166de/assets/ocr/'
NEW = 'https://raw.githubusercontent.com/Catfish-Y/video-subtitle-extractor-DirectML/001bbd93a027a70d724344c81d151ffb90c903d8/models/PP-OCRv6_medium_rec_onnx/'
MODELS = {
    'v5.onnx': (OLD+'latin_PP-OCRv5_rec_mobile.onnx','b20bd37c168a570f583afbc8cd7925603890efbcdc000a59e22c269d160b5f5a'),
    'med.onnx':(NEW+'inference.onnx','9c09abf0957f7968c7586464b7397b84ad2387a0497a351af40e9acc71b673ba'),
    'med.yml':(NEW+'inference.yml','991b700facf5b50a7de193468207d5f4255b538dde0d312ae3b7c7a9b6873129')}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check_models(root,download=False):
    for name,(url,target) in MODELS.items():
        path = root/name
        if download and not path.exists():
            subprocess.run(['curl','-q','-fsSL','--retry','3',url,'-o',str(path)],check=True)
        if sha(path.read_bytes())!=target:
            raise ValueError(name)


def roster(path):
    b = path.read_bytes()
    if sha(b)!=HASH:
        raise ValueError('Incorrect recognition test split')
    rows = []
    for r in json.loads(b)['documents']:
        a, = r['annotations']
        if not a['template'].endswith('-front'):
            continue
        f = a['fields']['front']['document_number']
        assert f['position'] and f['type']=='text' and isinstance(f['value'],str) and f['value']
        rows.append(dict(key=sha(r['_id'].encode()),template=a['template'][:-6],file=r['filename'],
                         position=f['position'],truth=f['value'],scene=a['scene_image']))
    assert len(rows)==1800 and sorted(Counter(r['template'] for r in rows).values())==[200]*9
    assert all(len({r[k] for r in rows})==1800 for k in ('key','file','truth'))
    rows.sort(key=lambda r:(r['template'],r['key']))
    for i,r in enumerate(rows):
        r.update(unit=i,control=i%200<40)
    return rows


class Stream:
    def __init__(self,root,wait):
        self.root,self.wait = root,wait
        self.parts = iter((i,x,min(67108864,s-x)) for i,s in enumerate(sizes) for x in range(0,s,67108864))
        self.file = None

    def read(self,n):
        buf = bytearray()
        while len(buf)<n:
            if self.file:
                b = self.file.read(n-len(buf))
                if b:
                    buf.extend(b)
                    continue
                self.file.close()
            item = next(self.parts,None)
            if not item:
                self.file = None
                break
            i,x,count = item
            path = self.root/f'part.{i:02}.{x:010}'
            for _ in range(self.wait):
                if path.exists():
                    break
                time.sleep(1)
            if path.stat().st_size!=count:
                raise ValueError(path)
            self.file = path.open('rb')
        return bytes(buf)


def extract(root,wait):
    import gzip
    output = root/'front'
    output.mkdir(exist_ok=True)
    selected = {}
    hashes = {}
    with gzip.GzipFile(fileobj=Stream(root,wait),mode='rb') as gz:
        with tarfile.open(fileobj=gz,mode='r|',bufsize=2**20) as archive:
            for info in archive:
                if info.name==LABEL:
                    b = archive.extractfile(info).read()
                    assert sha(b)==HASH
                    (root/'test.json').write_bytes(b)
                    selected = {'DocXPand-25k/documents/'+r['file']:r['unit'] for r in roster(root/'test.json')}
                elif info.name in selected:
                    idx = selected[info.name]
                    assert info.isfile() and idx not in hashes and info.size<30000000
                    b = archive.extractfile(info).read()
                    hashes[idx] = sha(b)
                    tmp = output/f'{idx:04}.tmp'
                    tmp.write_bytes(b)
                    tmp.replace(tmp.with_suffix('.jpg'))
                    if len(hashes)%100==0:
                        print('Fronts',len(hashes),flush=True)
        while gz.read(2**20):
            pass
    assert len(hashes)==len(set(hashes.values()))==1800
    manifest = [hashes[i] for i in range(1800)]
    lock = Path(__file__).parent/'images.json'
    if lock.exists() and manifest!=json.loads(lock.read_bytes()):
        raise ValueError('Image digests')
    (root/'images.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--wait',type=int,default=0)
    p.add_argument('--models',action='store_true')
    args = p.parse_args()
    if args.models:
        check_models(args.root,True)
    else:
        extract(args.root,args.wait)
