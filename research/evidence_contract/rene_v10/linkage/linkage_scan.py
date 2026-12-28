"""Audit the union of v9, historical branch and tag snapshots. No raw identifiers exported."""
import csv
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from subprocess import check_output
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REFS = ['c2eca0f76cc9eb2aeb23c158a545b0ac8607d2de',
        '0601ac242cf8cc0b040087b13440ce3ed3289f5e',
        '4110f22b94699d30950cd1c0b23532ee9ccaaa59',
        'c326328b8a36d0836650841c96de2751189158f1',
        '5eb84549f9be463d16c6f9ba030c496fda11a426']
CACHE = re.compile(r'(^|/)(roster|m20_metadata|reader_rapid_v5|reader_pp_v6)\.json$',re.I)
TERMS = ['capture_idx','fidx','physical_document_id','physical_id','field_id','field_records',
         'source_sha256','crop_sha256','capture_hash_chain','box_owner','token_idx','bbox',
         'detection_id','preprocess','event_log','checkpoint','hybrid','ecdf']

def git(*args):
    return check_output(['git', *args],cwd=ROOT)

def scan():
    stats = dict(refs=REFS, commits=int(git('rev-list','--count',*REFS)),
                 historical_paths=len(set(git('log','--format=','--name-only',*REFS).splitlines())-{b''}),
                 unique_blobs=0,zip_files=0,zip_members=0,gzip_files=0,lfs=0,original_cache_names=0)
    rows=[]
    def inspect(path, data, oid):
        if CACHE.search(path):
            stats['original_cache_names']+=1
        if data.startswith(b'version https://git-lfs.github.com/spec/'):
            stats['lfs']+=1
        if data.startswith(b'PK\x03\x04'):
            stats['zip_files']+=1
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for entry in z.infolist():
                    if not entry.is_dir():
                        stats['zip_members']+=1
                        inspect(path+'/'+entry.filename,z.read(entry),oid)
            return
        if data.startswith(b'\x1f\x8b'):
            stats['gzip_files']+=1
            data=gzip.decompress(data)
        content=data.lower()
        flags=[k for k in TERMS if k.encode() in content]
        if flags:
            rows.append((oid,path,'|'.join(flags),int('capture_idx' in flags and 'fidx' in flags)))
    ids=git('rev-list','--objects',*REFS).decode().splitlines()
    objects={line.split()[0]:line.partition(' ')[2] for line in ids}
    # Supply object IDs through a file to keep the batch streams independent.
    import tempfile
    with tempfile.TemporaryFile() as inp:
        inp.write(('\n'.join(objects)+'\n').encode())
        inp.seek(0)
        payload=io.BytesIO(check_output(['git','cat-file','--batch'],cwd=ROOT,stdin=inp))
    for oid,path in objects.items():
        ident,kind,size=payload.readline().split()
        assert ident.decode()==oid
        data=payload.read(int(size))
        assert payload.read(1)==b'\n'
        if kind==b'blob':
            stats['unique_blobs']+=1
            inspect(path,data,oid)
    with (HERE/'linkage_recovery_inventory.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['git_blob','representative_path_or_member','terms','both_indices'])
        w.writerows(rows)
    stats['joint_mentions']=sum(r[-1] for r in rows)
    stats['sha256']={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
        for p in [HERE/'linkage_recovery_inventory.csv',HERE/'linkage_protocol.md',HERE/'linkage_scan.py',
                  HERE.parents[1]/'g13/confirmatory_lock.json',
                  ROOT/'reviewer_artifact_v9/reference/S8_forensic_6_plus_1.csv',
                  ROOT/'reviewer_artifact_v9/data/deidentified_field_scores_v2.jsonl.gz',
                  *sorted((HERE.parents[1]/'rene_v9/linkage').glob('*.py'))]}
    (HERE/'linkage_provenance_manifest.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)

if __name__=='__main__':
    scan()
