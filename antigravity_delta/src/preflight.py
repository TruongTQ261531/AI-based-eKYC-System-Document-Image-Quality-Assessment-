"""Validate the actual model inventory, image pins and private cache before new inference."""
from paths import *
from inventory import inspect
from common import run,prepare,photos
from importlib.metadata import version
def check(root,cache,aux,tdata):
    assert __debug__ and sys.version_info[:2]==(3,12)
    for item in (AG/'ocr.lock').read_text().splitlines():
        k,v=item.split('==')
        assert version(k)==v,k
    prepare(root)
    run.replay.fetch(cache,False)
    labels=(cache/'labels').read_text().split()
    assert len(labels)==48
    payload=''.join(' '.join(labels[i:i+3])+'\n' for i in range(0,48,3))
    assert hashlib.sha256(payload.encode()).hexdigest()==run.replay.PINS['labels']
    assert inspect(root,aux,tdata)==read(OUT/'models.json')
    assert sum(1 for _ in photos(root))==1800
    print('Verified locked OCR stack, model inventory, decoder ordering, front files and passport pins')
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
