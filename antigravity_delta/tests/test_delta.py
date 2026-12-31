import json,csv,math,itertools,re,sys
from pathlib import Path
import pytest,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from paths import *
from queues import trajectory
from capture import quality,schema,presence
from design import exact
from impact import extension,compare,axis
from timing import order
@pytest.mark.parametrize('pairs',[
    [(1,1),(0,1),(0,1),(1,1)],[(1,0),(0,2),(1,0),(0,2),(1,1)],[(0,4),(1,3),(0,2),(0,1),(1,0)]])
def test_tie_permutations(pairs):
    y,x=np.array(pairs).T
    m,h=trajectory(y,x)
    orders=[y[list(q)] for q in itertools.permutations(range(len(y))) if all(x[i]>=x[j] for i,j in zip(q,q[1:]))]
    precision=[];area=[];risk=[]
    for z in orders:
        k=np.arange(1,len(z)+1)
        precision.append(np.mean((z.cumsum()/k)[z==1]))
        area.append(np.trapezoid(np.r_[0,z.cumsum()]/sum(z))/len(z))
        risk.append(np.mean(z[::-1].cumsum()/k))
    assert np.allclose(h,np.mean(np.cumsum(orders,axis=1),axis=0))
    for key,arr in [('ap',precision),('apfd',area),('aurc',risk)]:assert m[key]==pytest.approx(np.mean(arr))
@pytest.mark.parametrize('side,b,p,s,v,c,ok',[
    (160,25,59,3,75,0,True),(159,25,59,3,75,0,False),(200,24,59,3,75,0,False),
    (200,24,60,3,75,0,True),(200,25,60,2.9,75,0,False),(200,25,60,4,74,1,False),
    (200,40,87,4,79,3,False),(200,40,110,4,79,3,True),(200,40,89,4,75,1,True)])
def test_quality(side,b,p,s,v,c,ok):
    scores=[.05]*5;scores[c]=.8
    assert quality(side,b,p,s,v,scores)==ok
    assert not quality(side,b,p,s,v,scores,True)
@pytest.mark.parametrize('val,ok',[('a1-',True),('a_1',False),('a 1',False),('06',True),('',False),('Ω',False)])
def test_schema(val,ok):
    f={'id_number':dict(value=val,status='value'),'dob':dict(status='missing'),'expiry_date':dict(status='abstained')}
    assert schema(f)==ok
    assert not presence(f,list(f))
    f['dob']=dict(value='2023-02-29',status='value')
    assert not schema(f)
    f['dob']['value']='2024-02-29'
    assert schema(f)==ok
@pytest.mark.parametrize('n',[1,4,9,24,67,120])
def test_exact(n):
    assert 0<=exact(n,.4,0)<=.05+1e-12
    assert exact(n,.4,.1)==pytest.approx(exact(n,.4,-.1))
def test_budget_and_clipping():
    q=read(OUT/'queues.json')
    assert len(q)==72
    for r in q:
        assert round(r['n']/5)==r['k']
        for k in ['r20','ap','apfd','aurc']:assert 0<=r[k]<=1
    assert [(r['events'],r['hits']) for r in q if r['method']=='joint_t4']==[(84,26),(84,27),(83,23),(21,5),(21,4),(20,4),(49,25),(49,24),(48,23)]
    with (OUT/'recall.csv').open() as f:
        rows=list(csv.DictReader(f))
        assert len(rows)==sum(r['n']+46 for r in q)
        for r in rows:
            if r['budget']=='20':
                x,=[v for v in q if all(v[k]==r[k] for k in ('pair','mask','method'))]
                assert x['hits']==pytest.approx(float(r['expected_hits']))
def test_transfer():
    with (OUT/'transfer.csv').open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==48
    for r in rows:
        assert (int(r['accepted'])==0)==(r['risk']=='')
        if r['population'].startswith('M20-'):
            if r['source']=='rapid_v4': assert r['source_cut']=='' and float(r['coverage'])==0
            elif r['arm']=='raw_transfer': assert float(r['coverage'])==1
def test_control_coverage():
    with (OUT/'controls.csv').open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==120
    assert len({(r['population'],r['reader'],r['method']) for r in rows})==120
    assert all(not r['recall20'] for r in rows)
    assert sum(bool(r['auroc']) for r in rows)==sum(bool(r['aurc']) for r in rows)==90
def test_expansion():
    d=extension()
    assert d['pooled']['n']==3722 and d['pooled']['regressions']==24
    assert sum(v['outside'] for k,v in d.items() if k!='pooled')==70
    assert d['birth']['malformed']==93
    assert all(x['changes']>=2*x['regressions']+x['new']-x['old'] for x in d.values())
def test_inventory():
    m=read(OUT/'models.json')
    assert [m[k]['classes'] for k in ['4','5','Tiny','S','M','RapidM','Easy','Tess']]==[6625,504,6906,18710,18710,18710,97,111]
    assert len({m[k]['ordered_dictionary']for k in ('S','M','RapidM')})==1
    assert m['Tiny']['ordered_dictionary']!=m['S']['ordered_dictionary']
    assert len({r['sha256']for r in m.values()})==8
    for k,v in m.items():
        assert v['parameters']>0 and v['bytes']>0
        if k in ['4','5','M','S']:assert v['sha256']==read(V/'models.json')[k]['sha256']
def test_drift():
    r=compare([[1,0,None,None,.4,.2,.51,.3],[0,0,1,1,.3,.31,.3,.4]],.5)
    assert (r['raw'],r['normalized'],r['reference'],r['flips'],r['stable_shift'])==(1,0,1,1,1)
def test_order():
    assert len(set(tuple(order(i))for i in range(1,11)))>=8
    assert all(len(set(order(i)))==7 for i in range(1,11))
def test_bib():
    paper=ROOT/('paper' if (ROOT/'paper').exists() else 'manuscript_v13')
    def keys(p):return re.findall(r'@\w+\{([^,]+)',p.read_text())
    old=keys(paper/'references.bib')
    new=keys(AG/'docs/verified.bib')
    assert not set(old)&set(new) and len(new)==len(set(new))
    evidence=list(csv.DictReader((AG/'docs/sources.csv').open()))
    assert set(new)=={x['key'] for x in evidence}
    assert all(r['locator'] in (AG/'docs/verified.bib').read_text() and r['evidence'].startswith('https:') for r in evidence)
def test_provenance():
    assert sha(AG/'local/confirmatory_lock.json')=='e6945488679400b6ae1725fb83a0e09e8a2ae40965e99332ab804f0882fc332e'
    assert all(len(e)==2 and all(len(x)==3 for x in e) for e in lines(OUT/'en.jsonl') if e)
    assert len(lines(OUT/'en.jsonl'))==1896

def test_quantiles():
    from timing import stats
    q=stats(range(1,11))
    assert (q['q1'],q['median'],q['q3'],q['iqr'])==(3.25,5.5,7.75,4.5)
    for bad in ([1]*9,[1]*9+[float('inf')],[1]*9+[0]):
        with pytest.raises(AssertionError):stats(bad)

def test_partial_block_rejected():
    from timing import summarize,SEED
    h=dict(seed=SEED,blocks=10,warmup=8,affinity=1,inter=1,intra=1,lanes=1,opencv_threads=1)
    with pytest.raises(AssertionError):summarize(dict(host=h,observations=[]))

def test_locked_latency():
    groups=read(OUT/'archive.json')['latency']
    assert len(groups)==5
    for x,y,z in groups.values():assert math.isclose(y/x,z,rel_tol=1e-12)
    assert round(groups['rapid_v4'][2],3)==9.993

def test_proportions():
    rows=read(OUT/'planning.json')
    for r in rows:
        assert 0<=r['actual_size']<=r['alpha']+1e-13 and 0<=r['power']<=1
    assert {r['n'] for r in rows if r['arm']=='pooled'}=={24}

def test_separation():
    p=read(OUT/'purge.json')
    assert p['test']==p['retained']+p['excluded']
    assert p['scene_overlap']==p['image_overlap']==0
    assert p['recognition_overlap']==433 and p['validation_hashes']==5946
    assert len(p['manifest'])==4 and all(len(v)==64 for v in p['manifest'].values())
