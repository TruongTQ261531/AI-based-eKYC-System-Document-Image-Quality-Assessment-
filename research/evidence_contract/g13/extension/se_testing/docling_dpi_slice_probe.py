"""Source-slice replay of Docling PR #5031, not an end-to-end Docling run.
MIT upstream: https://github.com/docling-project/docling/pull/5031
The two save expressions and DPI expression are copied from pinned Git blobs.
"""
from PIL import Image, __version__ as pillow_version
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from types import SimpleNamespace

SOURCES = {
    'before': ('high_res_image.save(image_file)', 'high_res_image.save(fname)'),
    'after': ('high_res_image.save(image_file, dpi=(dpi, dpi))', 'high_res_image.save(fname, dpi=(dpi, dpi))'),
}

def probe():
    rows = []
    with TemporaryDirectory() as d:
        for version, expressions in SOURCES.items():
            for scale in (3.0, 4.0):
                for orientation in (0, 90):
                    fname = str(Path(d) / 'fixture.png')
                    high_res_image = Image.new('RGB', (60, 30), 'white')
                    env = dict(high_res_image=high_res_image, fname=fname, self=SimpleNamespace(scale=scale), _POINTS_PER_INCH=72.0)
                    if version == 'after':
                        exec('dpi = _POINTS_PER_INCH * self.scale', env)
                    with open(fname, 'wb') as image_file:
                        env['image_file'] = image_file
                        exec(expressions[0], env)
                    with Image.open(fname) as im:
                        first = im.info.get('dpi')
                    if orientation:
                        env['high_res_image'] = high_res_image.rotate(-orientation, expand=True)
                        exec(expressions[1], env)
                    with Image.open(fname) as im:
                        final = im.info.get('dpi')
                        im.verify()
                    local = all(v is not None and len(v)==2 and all(x>0 for x in v) for v in (first, final))
                    relational = local and all(abs(x - 72*scale) <= .02 for v in (first, final) for x in v)
                    rows.append(dict(version=version, scale=scale, orientation=orientation, first_dpi=first, final_dpi=final, png_valid=True, local_dpi_present=local, relational_dpi_correct=relational))
    assert len(rows)==8
    assert all(r['png_valid'] for r in rows)
    assert all(r['local_dpi_present']==r['relational_dpi_correct']==(r['version']=='after') for r in rows)
    return dict(scope='exact save expressions only, independent fixture; no Docling import or OCR', pillow=pillow_version, rows=rows)

if __name__ == '__main__':
    print(json.dumps(probe(), indent=2))
