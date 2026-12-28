"""Regenerate plot values. Optional --build runs pdfLaTeX, --exact compares PDF bytes."""
import argparse
import json
import shutil
from figures import draw
from reproduce_tables import OUT, REF, reference


def main(build=False, exact=False):
    folder = OUT/"figures"
    folder.mkdir(parents=True, exist_ok=True)
    for path, expected in draw.LOCK.items():
        assert draw.sha(path) == expected, path.name
    bars, table = draw.yield_data()
    assert reference("S13").read_bytes() == table.encode()
    values = dict(yield_values=bars, replay_values=draw.workflow(),
                  ranking_values=draw.ranking(), forest_values=draw.forest())
    for name, text in values.items():
        target = folder/(name.replace("_","-")+".tex")
        target.write_bytes(text.encode())
        assert target.read_bytes() == (draw.HERE/target.name).read_bytes(), name
    print("All four figure inputs match exactly.")
    if build or exact:
        for name in (*draw.FIGURES,"style"):
            shutil.copy(draw.HERE/(name+".tex"), folder)
        draw.HERE = folder
        draw.build()
        for entry in json.loads((REF/"pdf_hashes.json").read_bytes()):
            digest = draw.sha(folder/entry["file"])
            print(entry["file"],digest)
            if exact:
                assert digest == entry["sha256"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build",action="store_true")
    cli.add_argument("--exact",action="store_true")
    args = cli.parse_args()
    main(args.build,args.exact)
