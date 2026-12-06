"""Post-run diagnostic for dateutil's implicit two-digit-year pivot."""
import argparse
from collections import Counter
import json
from pathlib import Path

from dateutil.parser import _parser

from .methods import upstream_comparator
from .run import HERE, LOCAL


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('output', type=Path)
    args = arg.parse_args()
    base = args.output.resolve()
    if not base.is_relative_to(LOCAL.resolve()):
        arg.error('Inspect G11 material in its local directory')
    read = lambda name: json.loads((base / name).read_text(encoding='utf-8'))
    cfg = json.loads((HERE / 'config.json').read_text(encoding='utf-8'))
    compare = upstream_comparator(LOCAL, cfg['extractbench'])
    observations = read('observations.json')
    predictions = read('predictions.json')
    date_pairs = [(a['observable'], b['states']['extractbench_attributed'])
                  for a,b in zip(observations,predictions)
                  if a['case'].endswith('/date_full_century_loss/match_visible')]
    info = _parser.DEFAULTPARSER.info
    actual_year, actual_century = info._year, info._century
    original = sum(p[1]=='date' for _,p in date_pairs)
    variants = {}
    try:
        for year in (actual_year, 2076):
            info._year, info._century = year, year//100*100
            variants[year] = dict(Counter(
                compare(a['declared'],'date',a['text_slice'],extraction_source='native').equivalence_used
                for a,_ in date_pairs
            ))
    finally:
        info._year, info._century = actual_year, actual_century
    if variants[actual_year].get('date',0)!=original:
        raise ValueError('Current runtime pivot does not reproduce stored date admissions')
    print(json.dumps(dict(status='EXPLORATORY_POST_RUN',profiles=len(date_pairs),calendar_year=actual_year,
                          actual_date_admissions=original,variant_equivalence_counts=variants),indent=2))


if __name__ == '__main__':
    main()
