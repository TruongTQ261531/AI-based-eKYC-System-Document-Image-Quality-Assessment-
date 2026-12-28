"""Audit the pinned operator receipt without exporting private records or host metadata."""
from pathlib import Path
import hashlib
import json
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OUT = HERE/'results/private_audit.json'
ARCHIVE = '1afdbec1500863de98a81f8594c58039fb3a715e8a5883d0dee3ead8d215b3cc'
PAYLOAD = '4727d12f0b984c58e4d0f50120b1563cfd6c7f3997ec63943155fc4a4fb4061f'
RUNNER = 'c9fed619ddde4466041fd64f00f592ccaa9d1c5ce7750acc8c9f623c4c22eee6'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def locked():
    name = 'reviewer_artifact_v11/threshold/locked_inputs.json'
    archive = HERE/'historical.zip'
    if archive.exists():
        with ZipFile(archive) as z:
            return json.loads(z.read(name))
    return json.loads((HERE.parent/name).read_bytes())


def check(d):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    spec = locked()
    assert d['archive_sha256']==ARCHIVE and d['payload_sha256']==PAYLOAD
    assert d['runner_sha256']==RUNNER and d['lock']==spec['lock_sha256']
    assert d['dev'].keys()==spec['thresholds'].keys()
    for arm,fit in d['dev'].items():
        archived = spec['thresholds'][arm]
        assert fit['status']=='REFIT_FROM_PINNED_CHAINS'
        assert fit['accepted']==archived['accepted']==80 and fit['ties']==1
        assert fit['cutoff']==archived['cutoff'] and archived['available']==sum(spec['development'].values())==100
    counts = d['freeze']['statuses']
    assert counts=={'UNIQUE_INDEPENDENT_LINK':3136,'MISSING':752}
    assert sum(counts.values())==2*spec['enrollment']['eligible_fields']
    assert len(bytes.fromhex(d['freeze']['receipt']))==32
    links = d['linkage']
    assert links['geometric_iou_reverified'] is False and links['reader_cache_origin_independently_verified'] is False
    h = links['groups']['hidden']
    assert h['captures']==h['UNIQUE_INDEPENDENT_LINK']==h['shared']==6
    assert (h['crop_CE'],h['crop_EE'],h['crop_CC'])==(4,1,1)
    assert h['predictions_agree']==h['case_only']==2 and h['headroom_decrease']==0
    m = links['groups']['marginal']
    assert m['captures']==m['pp-v6_only']==m['UNIQUE_INDEPENDENT_LINK']==m['crop_EC']==1
    assert d['geometry']==dict(status='INCOMPLETE',error_type='ValueError')
    assert d['cache_status']=='CONDITIONAL_METADATA_ONLY'
    assert d['private_model_digests_matched']==3


def audit(path):
    if not __debug__ or sha(path.read_bytes())!=ARCHIVE:
        raise ValueError('Expected exact operator return with assertions enabled')
    with ZipFile(path) as z:
        assert z.namelist()==['receipt.json','SHA256'] and z.testzip() is None
        raw = z.read('receipt.json')
        assert sha(raw)==PAYLOAD and z.read('SHA256')==(PAYLOAD+'  receipt.json\n').encode()
    d = json.loads(raw)
    assert d['missing_or_ambiguous']==[]
    assert d['pinned_assets']==dict.fromkeys(['latin_PP-OCRv5_rec_mobile.onnx','v6_rec.onnx','v6_rec.yml'],True)
    safe = {k:d[k] for k in ('lock','runner_sha256','dev','geometry','linkage','freeze')}
    safe.update(archive_sha256=ARCHIVE,payload_sha256=PAYLOAD,private_model_digests_matched=3,
                cache_status='CONDITIONAL_METADATA_ONLY')
    check(safe)
    return safe


if __name__=='__main__':
    if len(sys.argv)>1:
        result = audit(Path(sys.argv[1]))
        if '--write' in sys.argv:
            OUT.write_text(json.dumps(result,indent=2)+'\n')
        assert result==json.loads(OUT.read_bytes())
    check(json.loads(OUT.read_bytes()))
    print('First return verified. See audit_geometry.py for the subsequent view check.')
