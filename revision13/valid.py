"""Extract and pin validation fronts with the original split bytes."""
import pathlib,sys,json,gzip,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'reviewer_artifact_v12'
sys.path.insert(0,str(BASE))
import inputs
from inputs import sha


def roster(root):
    inputs.HASH=json.loads((BASE/'results/exposure.json').read_bytes())['valid']['sha256']
    return inputs.roster(root/'valid.json')


def extract(root):
    out=root/'valid'
    out.mkdir(exist_ok=True)
    pins={}
    selected={}
    with gzip.GzipFile(fileobj=inputs.Stream(root,0)) as gz, tarfile.open(fileobj=gz,mode='r|',bufsize=2**20) as t:
        for info in t:
            if info.name==inputs.LABEL.replace('_test.json','_valid.json'):
                (root/'valid.json').write_bytes(t.extractfile(info).read())
                selected={'DocXPand-25k/documents/'+x['file']:x['unit'] for x in roster(root)}
            elif info.name in selected:
                i=selected[info.name]
                b=t.extractfile(info).read()
                assert i not in pins
                pins[i]=sha(b)
                (out/f'{i:04}.jpg').write_bytes(b)
        while gz.read(2**20): pass
    assert len(set(pins.values()))==len(pins)==1800
    order=[pins[i] for i in range(1800)]
    dst=HERE/'valid_pins.json'
    if dst.exists(): assert order==json.loads(dst.read_bytes())
    else: dst.write_text(json.dumps(order)+'\n')
    print('Verified validation roster',len(order))


if __name__=='__main__':
    extract(Path(sys.argv[1]))
