"""Select the public aggregate counters needed to reconstruct the locked t interval."""
import hashlib
import json
from pathlib import Path


def extract(g):
    lock = (g / 'confirmatory_lock.json').read_bytes()
    pins = json.loads(lock)
    obs = json.loads((g / 'confirmatory_aggregate.json').read_bytes())
    if hashlib.sha256(lock).hexdigest() != obs['preinference_lock_sha256']:
        raise ValueError("Lock does not match the archived execution")
    rq = obs['rq2_primary']
    return dict(lock_sha256=obs['preinference_lock_sha256'], primary=pins['primary'],
                enrollment={k: pins['enrollment'][k] for k in
                            ('ids_by_type', 'captures', 'physical_ids', 'eligible_fields')},
                thresholds={k: pins['thresholds'][k] for k in ('rapid-v5', 'pp-v6-medium')},
                development={p: panel['captures'] for p, panel in pins['thresholds']['calibration'].items()},
                overall_histogram=rq['signed_cluster_mean_distribution'],
                type_event_counts={k.split('/')[1]: r['only_source_transfer']['erroneous']
                                   for k, r in rq['sensitivity'].items() if k.startswith('type/')},
                check_only={k: rq[k] for k in ('estimate', 'stratified_cluster_se', 't_95',
                                                'bootstrap_95', 'valid_bootstrap_draws')})


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    print(json.dumps(extract(here.parents[1] / 'g13'), indent=2, sort_keys=True))
