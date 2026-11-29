"""Verify the complete extracted payload with only Python's standard library."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST = 'ARTIFACT_MANIFEST.json'


def verify(root=ROOT):
    paths = sorted(root.rglob('*'))
    linked = [p.relative_to(root).as_posix() for p in paths
              if p.is_symlink() or getattr(p, 'is_junction', lambda: False)()]
    if linked:
        return dict(status='FAIL', linked=linked)
    entries = json.loads((root/MANIFEST).read_bytes())['entries']
    found = {p.relative_to(root).as_posix() for p in paths if p.is_file()}
    expected = entries.keys() | {MANIFEST}
    missing, unexpected = sorted(expected-found), sorted(found-expected)
    invalid = []
    for name in sorted(entries.keys() & found):
        raw = (root/name).read_bytes()
        entry = entries[name]
        if len(raw)!=entry['bytes'] or hashlib.sha256(raw).hexdigest()!=entry['sha256']:
            invalid.append(name)
    return dict(status='FAIL' if missing or unexpected or invalid else 'PASS',
                files=len(found), payload_hashes=len(entries), missing=missing,
                unexpected=unexpected, invalid=invalid)


if __name__=='__main__':
    try:
        receipt=verify()
    except (OSError, KeyError, TypeError, ValueError) as error:
        receipt=dict(status='FAIL', error=type(error).__name__)
    print(json.dumps(receipt, sort_keys=True))
    sys.exit(receipt['status']!='PASS')
