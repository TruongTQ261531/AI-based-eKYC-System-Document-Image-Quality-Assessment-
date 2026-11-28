"""Run public CLI and synthetic checks and emit a machine-readable receipt."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
from time import monotonic

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[2]
REL = FOLDER.relative_to(ROOT).as_posix()
EC = FOLDER.parent.relative_to(ROOT).as_posix()
MODULE = 'research.evidence_contract.cloud_g01_g03'
PYTHON = [sys.executable, '-B', '-X', 'utf8']
UNITS = ('pytest', '--import-mode=importlib', '-p', 'no:cacheprovider', '-q')
INPUTS = (
    'public_recount.cjs', 'c2_37_fixture.cjs', 'test_c2_37_fixture.cjs', 'test_g06_regression.cjs',
    'c2_37_fixture_v2.py', 'test_c2_37_fixture_v2.py', 'differential_v2.py', 'g06_metric_replay.py',
    'test_g06_metric_replay.py', 'public_recount_receipt.json', 'fixture_receipt.json',
    'fixture_v2_receipt.json', 'g06_reproduction_receipt.json', 'reproduce_g06_v2.py',
)
INTEGRATION = (
    'tests/test_g03_5a_integration.py', 'tests/test_g04_5_compatibility.py',
    'human_gate/integration37.py', 'human_gate/integration37_fixture.py', 'human_gate/review.py',
    'human_gate/review.schema.json', 'oracle_reliability/g04_5_compatibility.py',
    'oracle_reliability/controls.py', 'oracle_reliability/mrz_ablation_v1.py',
    'oracle_reliability/policy.py', 'oracle_reliability/reporting.py',
    'oracle_reliability/semantic_registry.json', 'oracle_reliability/reference_registry.py',
    'oracle_reliability/workflow_requirements.txt',
)


def output(*command):
    return subprocess.check_output(command, cwd=ROOT, encoding='utf-8').strip()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def run(name, command, parser):
    start = monotonic()
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, check=False)
    stdout = completed.stdout.decode('utf-8', errors='replace')
    stderr = completed.stderr.decode('utf-8', errors='replace')
    display = ['python', *command[1:]] if command[0] == sys.executable else command
    record = dict(check=name, command=display, seconds=round(monotonic()-start, 3),
                  exit_code=completed.returncode,
                  stdout_sha256=hashlib.sha256(completed.stdout).hexdigest(),
                  stderr_sha256=hashlib.sha256(completed.stderr).hexdigest())
    try:
        record['result'] = parser(stdout, stderr)
    except (AssertionError, KeyError, TypeError, ValueError) as exc:
        record['error'] = str(exc) or type(exc).__name__
    if completed.returncode or 'error' in record:
        print(stdout, stderr, file=sys.stderr)
    print(f"{name}: exit {completed.returncode} {record.get('result', record.get('error'))}",
          file=sys.stderr, flush=True)
    return record


def g02(stdout, _):
    prior = read_json(FOLDER/'public_recount_receipt.json')
    data = json.loads(stdout)
    result = data['result']
    expected = {k: v['git_blob_sha'] for k, v in prior['source_blobs'].items()}
    assert data['source_blobs'] == expected, 'G02 git blob hash mismatch'
    assert result['checks'] == 269 and not result['failures'], 'G02 recount mismatch'
    return dict(checks=result['checks'], failures=result['failures'], historical_blobs_matched=len(expected))


def g03_v1(stdout, _):
    data = json.loads(stdout)
    prior = read_json(FOLDER/'fixture_receipt.json')
    assert data['passed'] == prior['passed'] and not data['failed'], 'G03 v1 test list mismatch'
    assert data['fixture_summary'] == prior['fixture_summary'], 'G03 v1 fixture summary mismatch'
    return dict(tests_passed=len(data['passed']), failed=data['failed'], historical_summary_matches=True,
                missing_truth_assignments=4096)


def legacy_g06(stdout, _):
    data = json.loads(stdout)
    assert data['counts'] == dict(passed=18, failed=0, total=18) and not data['failed']
    return data['counts']


def unittest_v2(_, stderr):
    match = re.search(r'Ran (\d+) tests?', stderr)
    assert match and int(match[1]) == 17 and 'OK' in stderr.splitlines(), 'G03 v2 unittest result'
    return dict(passed=int(match[1]), failed=0)


def checksum(stdout, _):
    data = json.loads(stdout)
    assert data['node_executed'] and data['python'] == data['js_reference'] == dict(
        scenarios=128, comparisons=2688, checksum='b3b46e04'), 'Historical differential signature mismatch'
    return data


def replay(stdout, _):
    data = json.loads(stdout)
    assert data['panels'] == 128 and data['metric_values'] == 2688, 'Incomplete panel/metric census'
    return data


def pytest_summary(stdout, _):
    clean = re.sub(r'\x1b\[[0-9;]*m', '', stdout)
    counts = {tag: int(match[1]) if (match := re.search(pattern, clean)) else 0 for tag, pattern in (
        ('passed', r'(\d+) passed'), ('subtests_passed', r'(\d+) subtests passed'),
        ('failed', r'(\d+) failed'), ('errors', r'(\d+) errors?'), ('skipped', r'(\d+) skipped'))}
    assert counts['passed'] and not (counts['failed'] or counts['errors'] or counts['skipped']), clean
    return counts


def reproduce():
    head = output('git', 'rev-parse', 'HEAD')
    started = datetime.now(timezone.utc).isoformat(timespec='seconds')
    preexisting = read_json(FOLDER/'public_recount_receipt.json')['source_blobs']
    public_files = {r['path']: r['git_blob_sha'] for r in preexisting.values()}
    files = sorted(set(public_files) | {f'{REL}/{f}' for f in INPUTS} | {f'{EC}/{f}' for f in INTEGRATION} |
                   {'.github/workflows/g06-public-replay.yml', f'{REL}/g06_v2_ci_requirements.txt'})
    hashes = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
    historical = read_json(FOLDER/'fixture_v2_receipt.json')
    pinned = {f'{REL}/{name}': h for name, h in historical['blobs'].items()}
    pinned[f'{EC}/oracle_reliability/reporting.py'] = historical['environment'].split()[-1]
    mismatches = []
    for file, expected in (pinned | public_files).items():
        raw = (ROOT/file).read_bytes()
        actual = hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
        if actual != expected:
            mismatches.append(dict(path=file, expected=expected, actual=actual))
    checks = [
        ('G02 public recount', ['node', f'{REL}/public_recount.cjs'], g02),
        ('G03 v1 fixture', ['node', f'{REL}/test_c2_37_fixture.cjs'], g03_v1),
        ('G06 v1 regression', ['node', f'{REL}/test_g06_regression.cjs'], legacy_g06),
        ('G03 v2 unittest', [*PYTHON, '-m', 'unittest', f'{MODULE}.test_c2_37_fixture_v2'], unittest_v2),
        ('G03 v2 legacy checksum', [*PYTHON, '-m', f'{MODULE}.differential_v2'], checksum),
        ('G03 v2 per-value replay', [*PYTHON, '-m', f'{MODULE}.g06_metric_replay'], replay),
        ('G03.5A synthetic regressions', [*PYTHON, '-m', *UNITS,
            f'{EC}/tests/test_g03_5a_integration.py', f'{EC}/tests/test_g04_5_compatibility.py'], pytest_summary),
        ('G06 v2 comparison regressions', [*PYTHON, '-m', *UNITS, f'{REL}/test_g06_metric_replay.py'], pytest_summary),
    ]
    results = [run(*args) for args in checks]
    deltas = next((r['result']['discrepancies'] for r in results if r['check']=='G03 v2 per-value replay'
                   and 'result' in r), [])
    failed = bool(mismatches or deltas or any(r['exit_code'] or 'error' in r for r in results))
    return dict(schema='g06-v2-independent-reproduction/1', baseline=head, started_utc=started,
                scope='PUBLIC_AND_SYNTHETIC_ONLY', status='FAIL' if failed else 'PASS_TECHNICAL',
                runtime=dict(python=platform.python_version(), node=output('node', '--version'),
                             system=platform.platform(), dependencies={n: version(n) for n in
                                 ('pytest', 'cryptography', 'numpy', 'Pillow', 'opencv-python-headless')}),
                input_sha256=hashes, verification=dict(historical_git_blobs=len(pinned | public_files),
                    historical_blob_mismatches=mismatches, metric_discrepancies=deltas),
                tests=results, full_evidence_contract_regression='NOT_RUN_OUTSIDE_SCOPED_REPLAY',
                limitations=[
                    'G02 recounts stored public rows and aggregate arithmetic.',
                    'Per-value replay compares overlapping endpoints from Python v2 and JavaScript v1.',
                    'Enrolled and qualified frame behavior is covered by synthetic controls.',
                    'G03.5A exercises fixture entry points with synthetic data only.',
                    'No inference, training, private records, production or scientific effectiveness verification.',
                ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--receipt', required=True, type=Path)
    args = parser.parse_args()
    receipt = reproduce()
    with args.receipt.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write('\n')
    return int(receipt['status'] != 'PASS_TECHNICAL')


if __name__ == '__main__':
    raise SystemExit(main())
