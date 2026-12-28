"""Reconcile the complete historical catalogue with the new cited subset."""
from pathlib import Path
import csv
import re
from collections import Counter
here = Path(__file__).resolve().parent
old = here.parents[1]/'rene_v9/literature'
m = here.parents[3]/'manuscript_v10'

def read(f):
    with f.open() as fd:
        return list(csv.DictReader(fd))

def write(f, data):
    with (here/f).open('w', newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)

rows=read(old/'reference_audit_v9.csv')
notes={x['key']:x for x in read(old/'source_notes.csv')}
checks=read(here/'reachability.csv')
bib=(m/'references.bib').read_text()
entries={key:dict(re.findall(r'^\s*(\w+)\s*=\s*\{(.*?)\},?$', body,re.M))
         for key,body in re.findall(r'@\w+\{(\w+),(.*?)\n\}',bib,re.S)}
order=re.findall(r'\\bibitem\[.*?\]%\s*\{(\w+)\}',(m/'main.bbl').read_text(),re.S)
assert len(rows)==len(notes)==43 and len(entries)==len(order)==36 and set(order)==set(entries)
uses=[]
for i,line in enumerate((m/'main.tex').read_text().splitlines(),1):
    for group in re.findall(r'\\cite\w*\{(.*?)\}',line):
        for key in group.split(','):
            note=notes[key]
            uses.append(dict(bib_key=key,number=order.index(key)+1,line=i,claim_scope=note['claim'],
                             support=note['scope'],status=note['status'],source=note['source']))
assert set(x['bib_key'] for x in uses)==set(order)
for r in rows:
    k=r['bib_key']
    assert (k not in entries)==(r['verification_status']=='UNVERIFIED')
    e=entries.get(k,{})
    for attr,col in [('author','authors_in_order_as_cited'),('title','title_as_cited'),('year','year')]:
        if e:
            assert e[attr]==r[col],k
    evidence=[x for x in checks if x['key']==k]
    assert evidence,k
    r.update(v10_number=order.index(k)+1 if e else '',decision='CITED' if e else 'WITHHELD',
             current_lines=' '.join(str(x['line']) for x in uses if x['bib_key']==k),
             current_locator=e.get('pages',e.get('articleno',e.get('howpublished',''))),
             current_doi=e.get('doi',''),current_url=e.get('url',''),
             network_records=len(evidence),http_200=sum(x['http']=='200' for x in evidence),
             publisher_confirmed='No blanket publisher confirmation')
write('reference_audit_v10.csv',rows)
write('citation_claim_mapping_v10.csv',uses)
print('43 historical entries, 36 cited,',len(uses),'uses.',Counter(r['verification_status'] for r in rows))
