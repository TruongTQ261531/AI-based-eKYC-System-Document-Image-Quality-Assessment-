"""Check the bytes saved from an anonymous Figshare download, without uploading anything."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

RELEASE=Path(__file__).resolve().parents[1]/'research/evidence_contract/rene_v13/artifact'


def compare(file):
    expected,name=(RELEASE/'SHA256SUMS').read_text().strip().split('  ')
    if file.samefile(RELEASE/name):
        raise ValueError('Select the separate downloaded copy, not the source ZIP')
    actual=sha256(file.read_bytes()).hexdigest()
    if actual!=expected:
        raise ValueError(f'Different release. Expected {expected}, received {actual}')
    with ZipFile(file) as z:
        if z.testzip() is not None or not {'Ekyc.pdf','supplementary_results_ekyc.pdf','verify.py','SHA256SUMS'}<=set(z.namelist()):
            raise ValueError('Incomplete download')
    return actual


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('download',type=Path)
    print('Downloaded bytes match the release SHA-256',compare(cli.parse_args().download))
