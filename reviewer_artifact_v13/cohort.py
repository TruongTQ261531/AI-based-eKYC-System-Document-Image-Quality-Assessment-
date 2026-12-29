"""Outcome-blind XFUND enrollment. Private working directory required."""
from collections import Counter
from pathlib import Path
import itertools
import json
import re
import subprocess
import sys
import unicodedata
import zipfile
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'reviewer_artifact_v12'
sys.path.insert(0,str(BASE))
from inputs import sha


def norm(x):
    return ' '.join(unicodedata.normalize('NFC',x).split())


def groups(signatures, distance, similarity):
    roots = list(range(len(signatures)))
    def find(i):
        while roots[i]!=i:
            i = roots[i]
        return i
    for i,j in itertools.combinations(roots.copy(),2):
        a,b = signatures[i]
        x,y = signatures[j]
        shared = len(b & y)
        if (a^x).bit_count()<=distance or (shared>=4 and shared>=similarity*len(b|y)):
            l,r = sorted([find(i),find(j)])
            roots[r] = l
    return [find(i) for i in range(len(roots))]


def enroll(work,fetch=False):
    cv2.setNumThreads(1)
    directory = work/'xf'
    directory.mkdir(exist_ok=True,parents=True)
    cache = work/'cache'
    cache.mkdir(exist_ok=True)
    pins = json.loads((HERE/'sources.json').read_bytes())
    for name,digest in pins.items():
        if fetch and not (directory/name).exists():
            subprocess.run(['curl','-q','-fsSL','--retry','3',
                'https://github.com/doc-analysis/XFUND/releases/download/v1.0/'+name,
                '-o',str(directory/name)],check=True)
        if sha((directory/name).read_bytes())!=digest:
            raise ValueError(name)
    prior = set(json.loads((BASE/'images.json').read_bytes()))
    prior.update(json.loads((BASE/'image_check/pins.json').read_bytes()).values())
    images,ids = set(),set()
    pages,rows,signatures = [],[],[]
    counts = Counter()
    for name in sorted(pins):
        if not name.endswith('.json'):
            continue
        lang,split,_ = name.split('.')
        with zipfile.ZipFile((directory/name).with_suffix('.zip')) as archive:
            for page in json.loads((directory/name).read_bytes())['documents']:
                info = page['img']
                data = archive.read(info['fname'])
                digest = sha(data)
                assert page['uid'] not in ids
                ids.add(page['uid'])
                if digest in images or digest in prior:
                    counts['duplicate_image']+=1
                    continue
                images.add(digest)
                im = cv2.imdecode(np.frombuffer(data,np.uint8),129)
                h,w = im.shape[:2]
                assert (w,h)==(info['width'],info['height'])
                lum = cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
                f = cv2.dct(np.float32(cv2.resize(lum,(32,32),interpolation=cv2.INTER_AREA)))[:8,:8].flatten()[1:]
                ph = int.from_bytes(np.packbits(f>np.median(f)).tobytes(),'big')
                keys = {norm(x['text']).casefold() for x in page['document']
                        if x['label'] in ('question','header') and norm(x['text'])}
                signatures.append((ph,keys))
                index = len(pages)
                boxes = set()
                start = len(rows)
                for x in page['document']:
                    if x['label']!='answer':
                        continue
                    text = norm(x['text'])
                    if not re.fullmatch(r'(?=.*[0-9])[a-zA-Z0-9 /.,+():_\-]{4,24}',text):
                        counts['text']+=1
                        continue
                    a,b,c,d = box = tuple(x['box'])
                    if not (0<=a<c<=w and 0<=b<d<=h and 5<=d-b<=c-a<=18*(d-b)):
                        counts['geometry']+=1
                        continue
                    if box in boxes:
                        counts['duplicate_box']+=1
                        continue
                    boxes.add(box)
                    p = round(.14*(d-b))
                    crop = im[max(b-p,0):d+p,max(a-p,0):c+p]
                    payload = cv2.imencode('.png',crop)[1].tobytes()
                    (cache/f'{len(rows)}.png').write_bytes(payload)
                    rows.append([index,text,sha(crop.tobytes())])
                pages.append(dict(lang=lang,split=split,n=len(rows)-start))
    assert len(ids)==995
    for key,args in [('group',(6,.7)),('broad',(10,.5))]:
        for page,g in zip(pages,groups(signatures,*args)):
            page[key]=g
    record = dict(pages=pages,rejected=counts,fields=len(rows),
                  roster=sha(json.dumps(rows,ensure_ascii=True).encode()))
    (work/'private.json').write_text(json.dumps(rows))
    (work/'roster.json').write_text(json.dumps(record,sort_keys=True,indent=1)+'\n')
    print(len(pages),len(rows),counts, [len(set(p[k] for p in pages)) for k in ['group','broad']])
    if (HERE/'roster.json').exists():
        assert record==json.loads((HERE/'roster.json').read_bytes())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    enroll(Path(sys.argv[1]),'--fetch' in sys.argv)
