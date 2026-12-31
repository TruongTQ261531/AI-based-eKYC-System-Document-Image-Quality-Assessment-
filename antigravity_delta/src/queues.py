"""Conditional comparison on each disagreement queue. Equal cost and uniform tie order."""
from paths import *
from stats13 import ap,rank
from baselines import rules,frozen,NAMES
from sensitivity import depths
from scipy.stats import rankdata
import numpy as np,math,csv
from collections import Counter
METHODS={'conf':'Old confidence','entropy':'Low entropy','margin':'Margin','gini':'Low token Gini','joint_geo':'GRC, five views','fusion':'RiskBlend fit','joint_t2':'Joint T2','joint_t4':'Joint T4'}
COST=dict(zip(METHODS,[0,0,0,0,10,0,14,26]))
REGIMES=['full','inside','eight']
def trajectory(y,x):
    assert 0<sum(y)<len(y)
    idx,starts=rank(x)
    sizes=np.diff(np.r_[starts,len(y)])
    p=np.add.reduceat(y[idx],starts)/sizes
    hits=np.cumsum(np.repeat(p,sizes))
    assert np.isclose(hits[-1],sum(y))
    # At retained size k keep the k lowest risk scores. Equal weight on k = 1..N.
    risk=np.cumsum(np.repeat(p,sizes)[::-1])/np.arange(1,len(y)+1)
    apfd=1-float(np.mean(rankdata(-x)[y==1]))/len(y)+.5/len(y)
    assert np.isclose(apfd,(sum(hits)/sum(y)-.5)/len(y))
    k=round(len(y)/5)
    return dict(n=len(y),events=int(sum(y)),k=k,hits=float(hits[k-1]),r20=float(hits[k-1]/sum(y)),
        ap=float(ap(y,(idx,starts))),apfd=apfd,aurc=float(risk.mean())),hits
def calculate():
    doc=read(B/'results/doc_scores.json')
    valid,test=read(V/'valid.json'),read(V/'test.json')
    assert len(doc)==len(test)==1800
    assert all(r['unit']==t['i']==i and (r['template']=='ID_CARD_TD2_B')==(t['g']==3) for i,(r,t) in enumerate(zip(doc,test)))
    assert Counter(r['template'] for r in doc if r['outside'])=={'ID_CARD_TD2_B':64}
    results=[]
    with (OUT/'recall.csv').open('w',newline='') as f:
        c=csv.writer(f,lineterminator='\n')
        c.writerow(['pair','mask','method','budget','k','expected_hits','recall'])
        for j,pair in enumerate(NAMES):
            q,y,s=rules(test,j,frozen(valid,j)[0])
            if j==1:
                depth=read(V/'small_depth.json')
                assert [r['i'] for r in depth]==[r['i'] for r in q]
                a,b=np.array([r['t2'] for r in depth]).T
            else:a,b=depths(j)
            s['joint_t2']=a*(1-b)
            inside=np.array([not doc[r['i']]['outside'] for r in q])
            eight=np.array([r['g']!=3 for r in q])
            for mask,keep,n in zip(REGIMES,[np.ones(len(q),bool),inside,eight],[1800,1736,1600]):
                for name in METHODS:
                    rec,h=trajectory(y[keep],s[name][keep])
                    results.append(dict(pair=pair,mask=mask,method=name,calls=COST[name],population=n,**rec))
                    for pct in [*range(5,51),None]:
                        for k in (range(1,len(h)+1) if pct is None else [round(len(h)*pct/100)]):
                            c.writerow([pair,mask,name,'absolute' if pct is None else pct,k,format(h[k-1],'.12g'),format(h[k-1]/rec['events'],'.12g')])
    assert len(results)==72
    assert [r['events'] for r in results if r['mask']=='full' and r['method']=='conf'][1:]==[21,49]
    return results
PANELS={'M519-TEST':('m519',''),'M519-REUSE':('m519_prosp',''),'M20-SHARED':('m20','_shared'),'M20-ALL1644':('m20','_all_1644')}
READERS=['rapid_v4','rapid_v5','pp_v6','easyocr_en_g2','tesseract_v5']
SIGNALS={'MobileNetV3':('B0_mobilenet_clean',0),'Tenengrad':('B1b_tenengrad_cgdiqa',0),'NA-TTA':('B3c_na_fixed_tta_bin',6),'Grid6':('CTRL_grid6_ex_bin',7),'Grid12':('CTRL_grid12_ex_bin',13),'GBDT':('B4b_msce_gbdt_in_ver',0)}
def archive():
    a=historic()
    panels={};signals=[];gates=[];latency={}
    for name,(key,suffix) in PANELS.items():
        p=a[key]
        m=p['h1_h2_field_prediction'+suffix]
        rows=[]
        for reader in READERS:
            r=m[reader]
            assert np.isclose(r['accuracy'],r['n_correct']/r['n_fields'])
            rows.append([r['n_correct'],r['n_fields']])
            for method,(signal,cost) in SIGNALS.items():
                score=r['metrics'].get(signal,{})
                signals.append([name,reader,method,cost,score.get('auroc'),score.get('aurc'),None])
            if key=='m519_prosp':
                l=p['latency_seconds'][reader]
                x=l['base'];z=x+l['null_probe']+l['ab_codh']
                latency[reader]=[x/750,z/750,z/x]
        panels[name]=rows
        k='h3_transfer_and_circuit_breaker'+('_all_1644' if suffix=='_all_1644' else '')
        for pair in p[k]['alpha_0.05']['pairs']:
            if not {pair['src'],pair['tgt']}<=set(READERS[:3]):continue
            assert pair['cb_halted']==0
            for arm in ('raw_transfer','guarded_uaha'):
                for signal in ['native_conf','na_codh_t4_bin']:
                    method=pair['methods'][signal]
                    u=method[arm]
                    assert np.isclose(u['accepted']/rows[0][1],u['cov'])
                    if key=='m20' and pair['src']=='rapid_v4':assert method['src_tau'] is None and u['accepted']==0
                    gates.append([name,pair['src'],pair['tgt'],arm,signal,method['src_tau'],u['accepted'],u['cov'],u['risk'] if u['accepted'] else None])
    assert len(gates)==48
    for fn,fields,rows in [('transfer','population source target arm signal source_cut accepted coverage risk',gates),('controls','population reader method extra_calls_max auroc aurc recall20',signals)]:
        with (OUT/(fn+'.csv')).open('w',newline='') as f:
            c=csv.writer(f,lineterminator='\n');c.writerow(fields.split());c.writerows(rows)
    return dict(accuracy=panels,latency=latency,coverage_ranges=[dict(population=k,arm=a,signal=s,minimum=min(q),maximum=max(q)) for k in panels for a in ['raw_transfer','guarded_uaha'] for s in ['native_conf','na_codh_t4_bin'] for q in [[r[7] for r in gates if (r[0],r[3],r[4])==(k,a,s)]]])
if __name__=='__main__':
    save(OUT/'archive.json',archive())
    save(OUT/'queues.json',calculate())
