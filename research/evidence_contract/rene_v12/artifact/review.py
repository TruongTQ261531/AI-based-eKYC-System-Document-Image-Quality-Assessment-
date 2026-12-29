"""Assemble a reviewer handoff without changing the sealed original or embedding private links."""
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PAPER = ROOT/'manuscript_v12'
SOURCE = HERE.parent/'doc45'
SEALED = HERE/'reviewer_artifact_v12.zip'
EXPECTED = '009ba8bb7e8b19a572f4c4737e944bab7beb8c458e4ea41b2c4c83d8fa4c4bd5'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(data):
    total = 0
    with ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None and not z.comment
        assert len(z.namelist())==len(set(z.namelist()))
        for entry in z.infolist():
            name = entry.filename
            assert not entry.comment and re.fullmatch(r'[\w./-]+',name)
            assert '..' not in name and not name.startswith('/')
            b = z.read(entry)
            if name.endswith('.zip'):
                total+=inspect(b)
                continue
            if name.endswith('.gz'):
                b = gzip.decompress(b)
            assert not re.search(rb'(?i)truongtq|laptrinhcuatao|AI-based-eKYC|@gmail\.com|/workspace/|/home/|[a-z]:\\Users|research/novelty-expansion|figshare\.com|BEGIN PRIVATE KEY',name.encode()+b),name
            total+=1
    return total


def build():
    frozen = SEALED.read_bytes()
    assert sha(frozen)==EXPECTED
    count = inspect(frozen)
    data = {SEALED.name:frozen,'supplementary_results.pdf':(PAPER/'supplementary/supplementary_results.pdf').read_bytes(),
            'README.md':(HERE/'reviewer_guide.md').read_bytes()}
    screen=HERE.parents[1]/'rene_v10/external_validation'
    for name in ('dataset_discovery_log.csv','dataset_eligibility_matrix.csv'):
        data['screening/'+name]=(screen/name).read_bytes()
    decisions = list(csv.DictReader(io.StringIO(data['screening/dataset_eligibility_matrix.csv'].decode())))
    assert len(decisions)==19
    assert [sum(row['eligibility_status']==status for row in decisions)
            for status in ('INELIGIBLE','BLOCKED_INPUT')]==[12,7]
    for f in ('PLAN.md','report.py','repeat.py','scores.json','summary.json','rows.tex'):
        data['doc45/'+f]=(SOURCE/f).read_bytes()
    assert data['doc45/rows.tex']==(PAPER/'supplementary/doc45_rows.tex').read_bytes()
    data['SHA256SUMS']=''.join(sha(b)+'  '+k+'\n' for k,b in data.items()).encode()
    target=HERE/'anonymous_supplement.zip'
    receipt=HERE/'review_handoff.json'
    if '--write' in sys.argv:
        with ZipFile(target,'w') as z:
            for k,b in data.items():
                z.writestr(ZipInfo(k),b,compress_type=ZIP_DEFLATED)
    with ZipFile(target) as z:
        assert z.namelist()==list(data)
        for k,b in data.items():
            assert z.read(k)==b
    assert inspect(target.read_bytes())==count+len(data)-1
    result = dict(archive_sha256=sha(target.read_bytes()),original_sha256=EXPECTED,
                  original_members_scanned_recursively=count,review_zip_byte_match=True,
                  anonymous_host_verified=False,submission_ready=False)
    if '--write' in sys.argv:
        receipt.write_text(json.dumps(result,indent=2)+'\n')
    assert result==json.loads(receipt.read_bytes())
    print(result)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    build()
