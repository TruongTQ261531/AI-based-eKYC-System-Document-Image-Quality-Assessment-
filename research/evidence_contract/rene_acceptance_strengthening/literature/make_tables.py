"""Rebuild the offline literature tables; no requests or bibliography edits."""
import csv
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[3]
V = ROOT / "manuscript_v8"
REGISTER = D.parents[1] / 'novelty_expansion/VERIFIED_PRIOR_ART_REGISTER.csv'


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def write(name, header, rows):
    with (D / name).open('w', encoding='utf-8', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(header.split('|'))
        for row in rows:
            assert len(row) == len(header.split('|')), row
            writer.writerow(row)


def references():
    bib = (D / "references.bib").read_text()
    entries = re.findall(r'@\w+\{(\w+),(.*?)\n\}', bib, re.S)
    assert len(set(k for k, _ in entries)) == len(entries) == bib.count('@')
    assert (V / "references.bib").read_text() == bib, "Compare manuscript bibliography against audited copy"
    fields = {k: dict(re.findall(r'^\s*(\w+)\s*=\s*\{(.*?)\},?$', body, re.M)) for k, body in entries}
    for field in ['title','doi','url']:
        values = [entry[field].lower() for entry in fields.values() if field in entry]
        assert len(values) == len(set(values)), field
    records = {row['bib_key']: row for row in read(ROOT/'manuscript/audit/V4_REFERENCE_PROVENANCE.csv')}
    notes = {row['key']:row for row in read(D/'source_notes.csv')}
    bbl = (V/'main.bbl').read_text()
    keys = re.findall(r'\\bibitem\[.*?\]%\s*\{(\w+)\}', bbl, re.S)
    assert len(keys) == len(set(keys)) == len(fields) and set(keys) == fields.keys(), keys
    citations, audit = [], []
    for i, line in enumerate((V/'main.tex').read_text().splitlines(),1):
        for group in re.findall(r'\\cite\w*\{([^{}]+)\}', re.split(r'(?<!\\)%',line)[0]):
            for k in map(str.strip, group.split(',')):
                assert k in fields, k
                record = notes[k]
                citations.append([k,keys.index(k)+1,i,record['claim'],record['scope'],record['status']])
    assert set(r[0] for r in citations) == fields.keys() == notes.keys()
    for num,k in enumerate(keys,1):
        f = fields[k]
        n = notes[k]
        if 'doi' in f:
            assert re.fullmatch(r'10\.\d{4,9}/\S+', f['doi'])
        if 'arxiv.org' in f.get('url',''):
            assert f['url'].split('/')[-1] in f['howpublished']
        audit.append([k,num,f['title'],f['author'],f['year'],f.get('booktitle', f.get('journal',f.get('howpublished'))),
                      f.get('volume',''),f.get('number',''),f.get('pages', f.get('articleno','')),f.get('doi',''),
                      f.get('url',''),n['status'],n['access'],n['source'],n['scope'],
                      records.get(k,{}).get('verification_note',''), ' '.join(str(c[2]) for c in citations if c[0]==k)])
    write('reference_audit.csv','bib_key|bbl_number|title_as_cited|authors_in_order_as_cited|year|venue_or_status|volume|issue|pages_or_article|doi|url|verification_status|access|external_evidence|claim_support_and_limits|v4_note_historical_only|main_tex_lines',audit)
    write('citation_claim_mapping.csv','bib_key|bbl_number|main_tex_line|claim_scope|support_and_limits|status',citations)
    print(len(audit),'references,',len(citations),'uses',dict(Counter(n['status'] for n in notes.values())))


def compatibility():
    export = ROOT/'reviewer_artifact/data/deidentified_field_scores_v2.jsonl.gz'
    assert hashlib.sha256(export.read_bytes()).hexdigest() == 'e14348e2659d5083ffa7368dc206bac9f78e30458e86ce9c4202b14ac60f81cc'
    counts = Counter()
    with gzip.open(export,'rt') as stream:
        for line in stream:
            row = json.loads(line)
            assert set(row) == set('suite in_m20_shared field_id cluster_id reader is_correct pred_equiv_group native_conf h_opt_t2 h_opt_t4 null_exact_fp h_0q_pixel_gate'.split())
            counts[row['reader']] += 1
    assert len(counts) == 5 and set(counts.values()) == {3144}
    write('riskblend_compatibility_matrix.csv','reader|rows|logits|aligned_class_probabilities|predictive_distribution|embeddings|activations|old_and_new_outputs|scalar_confidence|labeled_training_sets|held_out_labeled_development|test_labels|RiskBlend_v0.1.0|DeepGini|feasible',
          [[r,n,'absent; not required','absent; required','absent','absent; not required','absent; not required',
            'within-field equality only','yes','absent; required','absent; required','evaluation only',
            'C_INCOMPATIBLE','C_INCOMPATIBLE','scalar and cached optical rankings'] for r,n in sorted(counts.items())])


def overlap():
    prior = {r['register_id']:r for r in read(REGISTER)}
    out = []
    for item in read(D/'overlap_notes.csv'):
        row = prior[item['id']]
        out.append([row['title'],row['year'],item['status'],item['task'],item['access'],item['signals'],item['output'],item['regression'],item['budget'],item['metric'],item['dataset'],item['cost'],item['overlap'],item['distinction'],item['feasibility'],item['id'],item['evidence']])
    write('literature_overlap_matrix.csv','Paper|Year|Publication status|Task|Model access assumptions|Input signals|Output type|Regression definition|Review budget|Evaluation metric|Dataset|Computational cost|Overlap with current work|Distinct contribution of current work|Baseline feasibility|register_id|evidence_scope',out)


if __name__ == '__main__':
    overlap()
    compatibility()
    references()
