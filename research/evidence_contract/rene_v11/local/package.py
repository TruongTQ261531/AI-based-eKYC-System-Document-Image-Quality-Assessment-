from pathlib import Path
import sys
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

here = Path(__file__).resolve().parent
art = here.parents[3]/'reviewer_artifact_v11'
files = [here/'recover.py',here/'README.md',here.parents[1]/'g13/confirmatory_lock.json']
data = {p.name:p.read_bytes() for p in files}
for f in ['src/codh_core.py','src/field_adapter.py','linkage/build_private_crosswalk.py',
          'threshold/locked_inputs.json','image_check/replay.py','image_check/pins.json',
          'image_check/score.py','image_check/requirements.lock']:
    data[f] = (art/f).read_bytes()
path = here/'Desktop11.zip'
if '--refresh' in sys.argv:
    with ZipFile(path,'w') as z:
        for key,b in data.items():
            z.writestr(ZipInfo(key),b,compress_type=ZIP_DEFLATED)
with ZipFile(path) as z:
    assert z.testzip() is None and z.namelist()==list(data)
    assert all(z.read(k)==b for k,b in data.items())
