"""Single-boot G4 measurement. Keep the working directory private and external."""
from pathlib import Path
import datetime as dt
import fcntl
import hashlib
import json
import os
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1]
ORDER = (5, 6, 7, 8, 9, 10, 1, 2, 3, 4)
SOURCE = "e3a4b8388694749e092b71d23f5f62849924edd9"


def insist(ok, message):
    if not ok:
        raise RuntimeError(message)


def iso():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def write(path, data):
    tmp = path.with_suffix('.new')
    tmp.write_text(json.dumps(data, sort_keys=True, indent=2) + '\n')
    tmp.replace(path)


def check_machine(file):
    signature = Path('/proc/sys/kernel/random/boot_id').read_bytes().strip()
    insist(len(signature) == 36, "Cannot bind this run to one boot")
    if not file.exists():
        file.write_bytes(signature)
    insist(file.read_bytes() == signature, "Boot changed. Keep these results separate")
    assert len(os.sched_getaffinity(0)) == 1
    for proc in Path('/proc').glob('[0-9]*/comm'):
        try:
            name = proc.read_text().strip().lower()
        except (PermissionError, ProcessLookupError, FileNotFoundError):
            continue
        insist('antigravity' not in name, "A different workload is active")


def main(doc, aux, work, reference, extra_libs):
    insist(__debug__, 'Assertions required')
    for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[k] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    insist(not work.resolve().is_relative_to(BASE.parent), 'Use external private scratch space')
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = (work/'lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    private = work/'private-boot'
    check_machine(private)
    data = work/'records'
    data.mkdir(exist_ok=True)
    if not (data/'host.json').exists():
        (data/'host.json').write_bytes(reference.read_bytes())
    expected = json.loads(reference.read_bytes())
    sources = ['antigravity_delta/src/'+n+'.py' for n in ('bench','paths','extra_time','english','width')]
    sources += ['revision13/'+n+'.py' for n in ('schedule','common','sequential','stats13','valid')]
    sources += ['reviewer_artifact_v12/'+p for p in ('run.py','live.py','inputs.py','analyze.py',
                'image_check/replay.py','src/codh_core.py','images.json','results/doc_scores.json')]

    def integrity():
        for p in sources:
            b = subprocess.check_output(['git','show',SOURCE+':'+p],cwd=BASE.parent)
            insist((BASE.parent/p).read_bytes() == b, 'Source drift '+p)
        insist(json.loads((data/'host.json').read_bytes()) == expected, 'Host mismatch')
        check_machine(private)

    integrity()
    header = {'source':SOURCE, 'order':ORDER, 'logical_cpus':len(os.sched_getaffinity(0)),
              'same_boot_required':True,'start':iso(),
              'sources':{p:hashlib.sha256((BASE.parent/p).read_bytes()).hexdigest() for p in sources}}
    insist(not (work/'start.json').exists(), 'Each attempt requires a fresh, empty run directory')
    insist(not list(data.glob('*_*.json')), 'Existing samples cannot seed a fresh run')
    write(work/'start.json',header)
    for mode in ('primary','additional'):
        for b in ORDER:
            integrity()
            print(iso(), 'BEGIN', mode, b, flush=True)
            env = os.environ.copy()
            env.pop('PYTHONPATH',None)
            if mode=='primary':
                args = [BASE/'src/bench.py',doc,data,str(b)]
            else:
                if str(extra_libs)!='.':
                    env['PYTHONPATH']=str(extra_libs)
                args = [BASE/'src/extra_time.py',doc,aux,data,str(b)]
            subprocess.run([sys.executable,'-B',*args],env=env,check=True)
            integrity()
            pattern = f'{b:02}_*.json' if mode=='primary' else f'extra_{b:02}_*.json'
            files = sorted(data.glob(pattern))
            insist(len(files)==(7 if mode=='primary' else 3), 'Incomplete process block')
            receipt={'end':iso(),'block':b,'mode':mode,'same_boot_checked':True,
                     'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
            write(work/f'{mode}-{b:02}.json',receipt)
            print(iso(), 'COMPLETE', mode, b, flush=True)
    print(iso(), 'END', flush=True)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
