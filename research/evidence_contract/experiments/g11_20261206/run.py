"""Run G11 in a fresh gitignored directory and retain raw synthetic rows."""
import argparse
from collections import Counter
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
import subprocess
from time import perf_counter
import tracemalloc

from .analyse import summarize
from .cases import digest, panel
from .methods import evaluate, parse_all, upstream_comparator


HERE = Path(__file__).resolve().parent
EC = HERE.parent.parent
ROOT = EC.parent.parent
LOCAL = EC / 'local/g11_20261206'


def dump(path, data):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write('\n')


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args, cwd=ROOT):
    return subprocess.check_output(['git', *args], cwd=cwd, text=True).strip()


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('split', choices=['dev','final'])
    arg.add_argument('output', type=Path)
    a = arg.parse_args()
    a.output = a.output.resolve()
    if not a.output.is_relative_to(LOCAL.resolve()):
        arg.error('Output must remain inside the local G11 run directory')
    cpath = HERE / 'config.json'
    cfg = json.loads(cpath.read_text(encoding='utf-8'))
    if git('rev-parse','HEAD',cwd=LOCAL/'ExtractBench') != cfg['extractbench']['commit']:
        raise ValueError('Wrong upstream revision')
    if a.split == 'final':
        locked = ['config.json','cases.py','methods.py','parse.mjs','analyse.py','run.py','PROTOCOL.md']
        if git('status','--porcelain','--', *(str(HERE / p) for p in locked)):
            raise ValueError('Commit all benchmark inputs before the final test')
    a.output.mkdir(parents=True,exist_ok=False)
    start = perf_counter()
    tracemalloc.start()
    observations, worlds = panel(cfg,a.split)
    dump(a.output/'observations.json',observations)
    dump(a.output/'truth.json',worlds)
    parse_begin = perf_counter()
    parsed = parse_all([p['observable'] for p in observations],LOCAL,cfg)
    parse_seconds = perf_counter() - parse_begin
    compare = upstream_comparator(LOCAL,cfg['extractbench'])
    predictions = []
    counts = Counter()
    row_start = perf_counter()
    for entry, world in zip(observations,worlds):
        obs = entry['observable']
        if world['input_sha256'] != digest(obs):
            raise ValueError('Input binding mismatch')
        states = evaluate(obs,parsed,compare)
        if states is not None and set(states) != set(cfg['methods']):
            raise ValueError('Incomplete method mapping')
        counts['evaluated' if states is not None else 'paired_output_missing'] += 1
        predictions.append(dict(case=entry['case'],input_sha256=world['input_sha256'],states=states))
    inference_seconds = perf_counter()-row_start
    dump(a.output/'predictions.json',predictions)
    summary=summarize(worlds,predictions,cfg)
    dump(a.output/'aggregate.json',summary)
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    receipt=dict(
        schema='g11-run-receipt/1', split=a.split, head=git('rev-parse','HEAD'),
        configuration_sha256=file_sha(cpath), upstream_sha256=cfg['extractbench']['sha256'],
        package_lock_sha256=file_sha(LOCAL/'package-lock.json'),
        python=platform.python_version(), system=platform.system(), machine=platform.machine(),
        node=subprocess.check_output(['node','--version'],text=True).strip(),
        python_packages={name:importlib.metadata.version(name) for name in
                         ('cryptography','python-dateutil','rapidfuzz','numpy','scipy','Pillow')},
        counts=counts, reader_inference_calls=0, empirical_rights_used=False,
        production_references_opened=0, parsed_unique_literals=len(parsed),
        elapsed_seconds=perf_counter()-start, node_parse_seconds=parse_seconds, evaluation_seconds=inference_seconds,
        python_tracemalloc_peak_bytes=peak,
        raw_sha256={name:file_sha(a.output/name) for name in ('observations.json','truth.json','predictions.json','aggregate.json')},
        sources_sha256={name:file_sha(HERE/name) for name in ('cases.py','methods.py','parse.mjs','analyse.py','run.py','config.json','PROTOCOL.md')},
        command=['python','-B','-m','research.evidence_contract.experiments.g11_20261206.run',a.split,a.output.relative_to(ROOT).as_posix()],
    )
    dump(a.output/'receipt.json',receipt)
    print(json.dumps(dict(split=a.split,rows=summary['rows'],counts=counts,profiles=summary['profiles'],
                          elapsed_seconds=receipt['elapsed_seconds']),indent=2))


if __name__ == '__main__':
    main()
