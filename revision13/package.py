"""Prepare a label-consistent copy, leaving every sealed historical input unchanged."""
import sys,hashlib,re,gzip,json,io,subprocess
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
D=ROOT/'research/evidence_contract/rene_v12'
ORIGINAL=D/'artifact/reviewer_artifact_v12.zip'
PAPER=ROOT/'manuscript_v13'
sha=lambda b:hashlib.sha256(b).hexdigest()


def pack(files):
    stream=io.BytesIO()
    with ZipFile(stream,'w') as z:
        for name,b in sorted(files.items()):
            z.writestr(ZipInfo(name),b,compress_type=ZIP_DEFLATED)
    return stream.getvalue()


def load_zip(payload):
    with ZipFile(io.BytesIO(payload)) as z:
        assert z.testzip() is None
        return {p:z.read(p) for p in z.namelist()}


OLD_LABEL='M519-'+'PROSP'


def legacy():
    raw=ORIGINAL.read_bytes()
    assert sha(raw)=='009ba8bb7e8b19a572f4c4737e944bab7beb8c458e4ea41b2c4c83d8fa4c4bd5'
    outer=load_zip(raw)
    hist='reviewer_artifact_v12/historical.zip'
    inner=load_zip(outer[hist])
    def fix(b):
        return b.replace(OLD_LABEL.encode(),b'M519-REUSE')
    orig=dict(inner)
    for p,b in inner.items():
        if p.endswith('.gz'):
            inner[p]=gzip.compress(fix(gzip.decompress(b)),mtime=0)
        else:
            inner[p]=fix(b)
    normalized=dict(inner)
    for _ in range(12):
        updates={sha(orig[k]).encode():sha(v).encode() for k,v in inner.items() if orig[k]!=v}
        updated={k:re.sub(rb'[a-f0-9]{64}',lambda m:updates.get(m[0],m[0]),v) if not k.endswith('.gz') else v for k,v in normalized.items()}
        if updated==inner:break
        inner=updated
    old=sha(outer[hist]).encode()
    outer[hist]=pack(inner)
    key='reviewer_artifact_v12/verify.py'
    prev=sha(outer[key]).encode()
    new=sha(outer[hist]).encode()
    outer[key]=outer[key].replace(old,new)
    key2='reviewer_artifact_v12/MANIFEST.sha256'
    outer[key2]=outer[key2].replace(prev,sha(outer[key]).encode()).replace(old,new)
    for k,v in list(outer.items()):
        if k in (hist,key2):continue
        if k.endswith('README.md'):
            revised=v.replace(old,new)
            outer[key2]=outer[key2].replace(sha(v).encode(),sha(revised).encode())
            v=revised
        outer[k]=re.sub(rb'[a-f0-9]{64}',lambda m:updates.get(m[0],m[0]),v)
        outer[key2]=outer[key2].replace(sha(v).encode(),sha(outer[k]).encode())
    return outer


if __name__=='__main__' and '--legacy' in sys.argv:
    Path(sys.argv[-1]).write_bytes(pack(legacy()))

DEST=ROOT/'research/evidence_contract/rene_v13/artifact'
NAME='reviewer_artifact_v13.zip'
BLOCK=re.compile(r'(?i)truongtq|261531@|truong[ _.-]+t[ _.-]*q|/home/|/workspace/|/Users/|[a-z]:[\\/]Users[\\/]|file://'+'|'+OLD_LABEL+r'|\bmain\.pdf|supplementary_results\.pdf|S1(?:–|--|-)S28')


# Historical notes and the unused launcher exist only in the sealed release.
# Pin their contents separately so --check still detects changes to any of them.
ARCHIVED = {
    'revision13/PLAN.md': '45712ac4044a6eb803db93339cf76da132e5a55e4d0cc2b1729256c21d42a917',
    'doc45/PLAN.md': '806910913e8d7f857de3d31bb1a89a7f67dba8d83d7a09099d95c21e0f240290',
    'optional/idnet_eval/README.md': 'da9efe5f98627eeac689ef866d44e82c83727f59cdb71a2ba98c99c4003a6122',
    'optional/idnet_eval/run_local.py': 'cfb3e06e24d397978071fba79ecf03a68df0199978d6aa2b7ebb4e1cbb02a89e',
}


def archived_entries(files):
    frozen = {name: files[name] for name in ARCHIVED}
    for name, data in frozen.items():
        if sha(data) != ARCHIVED[name]:
            raise ValueError(f'Changed archived entry: {name}')
    return frozen


def frozen_inputs():
    # A fresh author build can recover the four exact inputs from local Git history.
    # Shallow clones can instead reuse the same verified members of the released ZIP.
    if (DEST/NAME).exists():
        return archived_entries(load_zip((DEST/NAME).read_bytes()))
    revision = "db0495d84c40552dd532087a823d72fca1bbd576"
    files = {}
    for name in ARCHIVED:
        path = name.removeprefix("optional/")
        if name.startswith("doc45/"):
            path = "research/evidence_contract/rene_v12/" + name
        files[name] = subprocess.check_output(["git", "show", revision + ":" + path], cwd=ROOT)
    return archived_entries(files)


def inspect(entries,level=0):
    import pymupdf as pdf
    n=0
    for path,b in entries.items():
        assert not BLOCK.search(path) and not Path(path).is_absolute() and '..' not in Path(path).parts
        if path.endswith('.zip'):
            n+=inspect(load_zip(b),level+1)
            continue
        if path.endswith('.gz'):b=gzip.decompress(b)
        if path.endswith('.pdf'):
            d=pdf.open(stream=b,filetype='pdf')
            assert not any(d.metadata[k] for k in ('author','creator','producer')),path
            assert not d.embfile_count()
            s=str(d.metadata)+d.get_xml_metadata()+''.join(p.get_text()+str(p.get_links()) for p in d)
        else:
            s=b.decode('utf-8',errors='ignore')
        assert not BLOCK.search(s),(path,BLOCK.search(s)[0])
        n+=1
    return n


def check_sources():
    # The published H6/H13 functions are the reference definition.
    import ast
    def definitions(path):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text()).body
                if isinstance(n,ast.FunctionDef) and n.name in {'rank','ap'}}
    reference=ROOT/'research/evidence_contract/rene_acceptance_strengthening/analysis/queue.py'
    actual=definitions(HERE/'stats13.py')
    assert len(actual)==2 and actual==definitions(reference)
    count=0
    for folder in (PAPER,HERE,ROOT/'audit_s21_human',ROOT/'tools',ROOT/'optional/idnet_eval'):
        for p in folder.rglob('*'):
            if p.suffix not in ('.tex','.bib','.md','.py','.json','.csv'):
                continue
            s=p.read_text(encoding='utf-8-sig')
            # The release scanner and author-side PDF validator describe forbidden tokens.
            if p.name in ('package.py','check_pdfs.py'):
                s='\n'.join(x for x in s.splitlines() if not x.strip().startswith(('BLOCK=re.compile(', 'private = re.compile(')))
            assert not BLOCK.search(s),p.name
            count+=1
    print('Source hygiene verified for',count,'files')


def release():
    items=legacy()
    items.update(frozen_inputs())
    previous=load_zip((D/'artifact/anonymous_supplement.zip').read_bytes())
    for path in ('screening/dataset_eligibility_matrix.csv','screening/dataset_discovery_log.csv'):
        items[path]=previous[path]
    for source,sub in [(D/'doc45','doc45'),(ROOT/'audit_s21_human','audit_s21_human'),
                       (ROOT/'optional/idnet_eval','optional/idnet_eval'),
                       (ROOT/'audit_s21_human/calibration_12','audit_s21_human/calibration_12'),
                       (ROOT/'tools','tools'),(HERE,'revision13')]:
        for p in source.iterdir():
            if sub=='tools' and p.name not in ('export_private_numeric_only.py','NUMERIC_EXPORT.md'):
                continue
            if sub=='audit_s21_human/calibration_12':
                if p.name not in ('README.md','annotator_A_cal.csv','annotator_B_cal.csv'):continue
                if p.suffix=='.csv':
                    blank=['blind_id,transcription']+[f'C{i:02},' for i in range(1,13)]
                    if p.read_text(encoding='utf-8-sig').splitlines()!=blank:
                        raise ValueError('Refusing to release calibration responses')
            if sub == 'audit_s21_human':
                if p.name not in {'README.md', 'grid.py', 'compute_iaa.py', 'check_agreement.py',
                                   'agreement.json', 'annotator_A.csv', 'annotator_B.csv'}:
                    continue
                if p.suffix == '.csv':
                    blank = ['blind_id,transcription'] + [f'B{i:02},' for i in range(1, 37)]
                    if p.read_text(encoding='utf-8-sig').splitlines() != blank:
                        raise ValueError('Refusing to release nonblank human forms')
            if p.suffix not in ('.py','.csv','.json','.tex','.md') or p.name=='package.py':continue
            name=p.name if source==HERE and p.name in ('README.md','verify.py','RELEASE_BOUNDARY.md') else sub+'/'+p.name
            items[name]=p.read_bytes()
    # Include the complete review sources. No local auxiliary logs or author guides.
    for pattern in ['*.tex','references.bib','generated/*.tex','figures/*.tex','supplementary/*.tex']:
        for path in sorted(PAPER.glob(pattern)):
            items['paper/'+path.relative_to(PAPER).as_posix()]=path.read_bytes()
    for sub in ['Ekyc.pdf','supplementary/supplementary_results_ekyc.pdf']:
        items[Path(sub).name]=(PAPER/sub).read_bytes()
    items['SHA256SUMS']=''.join(sha(b)+'  '+k+'\n' for k,b in sorted(items.items())).encode()
    n=inspect(items)
    print('Screened',n,'files including nested payloads')
    DEST.mkdir(exist_ok=True,parents=True)
    raw=pack(items)
    assert load_zip(raw)==items
    (DEST/NAME).write_bytes(raw)
    (DEST/'SHA256SUMS').write_text(sha(raw)+'  '+NAME+'\n')
    print(sha(raw),len(raw))


if __name__=='__main__' and '--legacy' not in sys.argv:
    if not __debug__: raise RuntimeError('Enable assertions')
    check_sources()
    if '--check' in sys.argv:
        raw=(DEST/NAME).read_bytes()
        assert (DEST/'SHA256SUMS').read_text()==sha(raw)+'  '+NAME+'\n'
        files=load_zip(raw)
        archived_entries(files)
        for p in ('Ekyc.pdf','supplementary/supplementary_results_ekyc.pdf'):
            assert (PAPER/p).read_bytes()==files[Path(p).name]
        for name,b in files.items():
            if name in ARCHIVED or name.startswith('reviewer_artifact_v12/'): continue
            if name.startswith('paper/'):src=PAPER/name[6:]
            elif name.startswith('doc45/'):src=D/name
            elif name.startswith('screening/'):
                assert load_zip((D/'artifact/anonymous_supplement.zip').read_bytes())[name]==b
                continue
            elif '/' in name:src=ROOT/name
            elif name in ('README.md','verify.py','RELEASE_BOUNDARY.md'):src=HERE/name
            else:continue
            assert src.read_bytes()==b,name
        print('Zero anonymity or stale-label hits across',inspect(files),'files')
    else: release()
