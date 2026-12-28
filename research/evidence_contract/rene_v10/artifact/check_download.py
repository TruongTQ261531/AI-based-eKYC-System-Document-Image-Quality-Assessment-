"""Compare a separately downloaded review ZIP. This does not certify host anonymity."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import argparse
import json

def verify(path):
    release = json.loads(Path(__file__).with_name('artifact_sha256_manifest.json').read_bytes())
    digest=sha256(path.read_bytes()).hexdigest()
    if digest!=release['zip_sha256']:
        raise ValueError('Wrong bytes or edition')
    with ZipFile(path) as z:
        names=['reviewer_artifact_v10/'+name for name in release['files']]
        if z.namelist()!=names or z.testzip() is not None:
            raise ValueError('Unexpected archive inventory')
        for key,expected in release['files'].items():
            if sha256(z.read('reviewer_artifact_v10/'+key)).hexdigest()!=expected:
                raise ValueError('Invalid member '+key)
    return {'sha256':digest,'members':len(names),'bytes_match':True,'blind_host':'NOT_ASSESSED'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('download',type=Path)
    print(json.dumps(verify(parser.parse_args().download)))
