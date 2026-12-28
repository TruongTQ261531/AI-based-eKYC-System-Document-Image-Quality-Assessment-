"""Check the geometry-only operator return separately from the first recovery attempt."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from audit_return import OUT as PRIOR, check as check_previous, locked, sha

OUT = PRIOR.with_name('geometry_audit.json')
ARCHIVE = '16ec6bca809b3c95cca71ede3eadb180d7b2aecab1348b07647e616bdda1b33f'
PAYLOAD = '4c4023efe814095e25f87d5900455ef2491685ee62266233c83d9d6b5b268bc6'
RUNNER = '967c55bd10bc79f198a6eff88724568f1a5419fe8efd3cb201e0a00d0ca1ebdf'
COMMON = ('lock','dev','freeze','linkage')
VERSIONS = {'python':'3.11.4','numpy':'2.4.6','opencv-python':'5.0.0.93',
            'onnxruntime':'1.24.4','rapidocr-onnxruntime':'1.4.4','scipy':'1.17.1'}


def previous():
    d = json.loads(PRIOR.read_bytes())
    check_previous(d)
    return d


def check(d):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    prior = previous()
    assert (d['archive_sha256'],d['payload_sha256'],d['runner_sha256'])==(ARCHIVE,PAYLOAD,RUNNER)
    assert d['previous_payload_sha256']==prior['payload_sha256']
    assert all(d[k]==prior[k] for k in COMMON)
    assert d['private_model_digests_matched']==prior['private_model_digests_matched']==3
    assert d['runtime_versions_checked'] is True
    g = d['geometry']
    assert set(g)=={'status','recognition','counts','comparison'}
    assert g['status']=='GEOMETRY_CHECKED' and g['recognition']=='NOT_RUN' and g['comparison']=={}
    n = locked()['enrollment']['captures']
    assert n==720 and g['counts']==dict(views=n,stored_inverse=n,boxes=1644)
    # Each shared box contributes two reader links, each exclusive box one.
    # There are no ambiguous positions in the frozen manifest.
    counts = d['freeze']['statuses']
    both = counts['UNIQUE_INDEPENDENT_LINK']-g['counts']['boxes']
    assert both==1492 and g['counts']['boxes']-both==152
    assert d['geometry_scope']=='VIEW_HASH_AND_ORDERED_ROLE_OWNER'
    assert d['cache_origin_verified'] is False and d['independent_crop_digests_checked']==0


def audit(path):
    if not __debug__ or sha(path.read_bytes())!=ARCHIVE:
        raise ValueError('Expected the fixed geometry-only return')
    with ZipFile(path) as z:
        assert z.namelist()==['receipt.json','SHA256'] and z.testzip() is None
        raw = z.read('receipt.json')
        assert sha(raw)==PAYLOAD and z.read('SHA256')==(PAYLOAD+'  receipt.json\n').encode()
    source = json.loads(raw)
    assert source['missing_or_ambiguous']==[] and 'geometry_preflight' not in source
    assert source['environment']==VERSIONS
    assert source['pinned_assets']==dict.fromkeys(['latin_PP-OCRv5_rec_mobile.onnx','v6_rec.onnx','v6_rec.yml'],True)
    result = {k:source[k] for k in (*COMMON,'geometry','runner_sha256')}
    result.update(archive_sha256=ARCHIVE,payload_sha256=PAYLOAD,
                  previous_payload_sha256=previous()['payload_sha256'],
                  private_model_digests_matched=3,runtime_versions_checked=True,
                  geometry_scope='VIEW_HASH_AND_ORDERED_ROLE_OWNER',
                  cache_origin_verified=False,independent_crop_digests_checked=0)
    check(result)
    return result


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',nargs='?',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    if args.write and not args.archive:
        parser.error('--write requires the exact private return')
    if args.archive:
        result = audit(args.archive)
        if args.write:
            OUT.write_text(json.dumps(result,indent=2)+'\n')
        assert result==json.loads(OUT.read_bytes())
    check(json.loads(OUT.read_bytes()))
    print('720 view hashes and 1,644 ordered role/owner checks reported. OCR not run.')
