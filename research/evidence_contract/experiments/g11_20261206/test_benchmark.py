"""Known behavior, denominator and exposure checks for the full G11 slice."""
import copy
import json
from pathlib import Path

from research.evidence_contract.experiments.g11_20261206.analyse import counts, rates, hidden_bounds
from research.evidence_contract.experiments.g11_20261206.cases import panel
from research.evidence_contract.experiments.g11_20261206.methods import evaluate, parse_all, segment_support, upstream_comparator
from research.evidence_contract.experiments.g11_20261206.run import LOCAL

CONFIG = json.loads(Path(__file__).with_name('config.json').read_text(encoding='utf-8'))


def small():
    cfg = copy.deepcopy(CONFIG)
    cfg['dev']['profiles'] = 1
    return panel(cfg,'dev')


def test_independent_truth_and_indistinguishable_observations():
    obs, truth = small()
    by_case = {item['case']:i for i,item in enumerate(obs)}
    for mode in CONFIG['reader_modes']:
        clean = by_case[f'dev-000/document_clean/{mode}']
        hidden = by_case[f'dev-000/document_hidden_substitution/{mode}']
        assert obs[clean]['observable'] == obs[hidden]['observable']
        assert truth[clean]['eligible'] is True and truth[hidden]['eligible'] is False
        if mode in {'match_visible','alternate'}:
            assert truth[clean]['fault'] is not truth[hidden]['fault']


def test_decoders_and_frozen_adapter():
    obs, _ = small()
    all_obs = {item['case'].split('/')[1]:item['observable'] for item in obs if item['case'].endswith('/match_visible')}
    parsed = parse_all(list(all_obs.values()),LOCAL,CONFIG)
    comparison = upstream_comparator(LOCAL, CONFIG['extractbench'])
    clean = all_obs['document_clean']
    correct = evaluate(clean, parsed, comparison)
    damaged = evaluate(all_obs['checksum_damage'],parsed,comparison)
    citation = evaluate(all_obs['segment_misbinding'],parsed,comparison)
    assert correct['d4_checked'][0] == 'NO_FAULT'
    assert correct['mrz_native'][0] == 'NO_FAULT'
    assert correct['extractbench_attributed'][0] == 'NO_FAULT'
    assert damaged['mrz_native'][0] == damaged['d4_checked'][0] == 'UNKNOWN'
    assert damaged['lmdx_segment'][0] == 'NO_FAULT'
    assert citation['lmdx_segment'][0] == citation['mrz_native_span'][0] == 'UNKNOWN'
    assert evaluate(dict(clean,emitted=None),parsed,comparison) is None
    assert not segment_support(dict(clean,citation='unlisted'))


def test_missing_denominators():
    obs, world = small()
    assert len(obs) == 40
    pairs = [(w, None if w['fault'] is None else 'UNKNOWN') for w in world]
    c = counts(pairs)
    assert c['missing_output'] == 10 and c['unknown'] == 30
    assert c['eligible'] == 6 and c['ineligible'] == 24
    assert rates(c)['coverage'] == 0 and rates(c)['selective_risk'] is None
    assert hidden_bounds(pairs,CONFIG['reader_modes'])['missing_truth'] == 10


def test_extractbench_official_component_numerical_examples():
    comparison = upstream_comparator(LOCAL,CONFIG['extractbench'])
    assert comparison('2025-12-31','date','31/12/2025').verified
    assert not comparison('2025-12-31','date','251231').verified
