"""Bootstrap a separate Python 3.12 CPU environment outside Git and run the locked IDNet protocol."""
import argparse
import hashlib
from pathlib import Path
import os
import shutil
import subprocess
import sys
import venv

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent if HERE.parent.name=='optional' else HERE.parent


def main():
    os.environ["PYTHONUTF8"]="1"
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path,help='Private directory on a drive with room for 20 publisher archives')
    parser.add_argument('--preflight',action='store_true',help='Check dependencies and Zenodo metadata without downloading the archives')
    a=parser.parse_args()
    work=a.work.resolve()
    if ROOT in [work,*work.parents] or any((p/'.git').exists() for p in [work,*work.parents]):
        parser.error('Choose a private folder outside all version control and the extracted reviewer ZIP')
    if sys.version_info[:2]!=(3,12) or sys.maxsize<2**32 or not shutil.which('curl'):
        parser.error('Requires Python 3.12 x64 and curl')
    work.mkdir(parents=True,mode=0o700,exist_ok=True)
    env=work/'idnet-cpu'
    exe=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if not env.exists():venv.EnvBuilder(with_pip=True).create(env)
    req=ROOT/'reviewer_artifact_v12/image_check/requirements.lock'
    def run(*args):
        subprocess.run([str(exe),'-B',*args],cwd=ROOT,check=True)
    run('-m','pip','install','--only-binary=:all:','-r',str(req))
    run('-m','pip','check')
    run('revision13/tests.py')
    if a.preflight:
        run('-c',"import sys; sys.path.insert(0,sys.argv[1]); import evaluate as e; f=e.catalog(); print('Types',len(f),'Archive bytes',sum(r['size'] for _,r in f.values()))",str(HERE))
        return
    run(str(HERE/'evaluate.py'),str(work))
    report=work/'report.json'
    print('Report SHA-256',hashlib.sha256(report.read_bytes()).hexdigest())


if __name__=='__main__':main()
