"""Exact planning scenarios conditional on a fixed number of independent regression events."""
from paths import *
from scipy.stats import binom
import numpy as np
def exact(n,discordance,effect):
    # Hits by A alone, B alone or both/neither. Two-sided conditional sign test.
    assert 0<=abs(effect)<=discordance<=1 and discordance>0
    m=np.arange(n+1)
    k=binom.ppf(.025,m,.5).astype(int)
    k-=binom.cdf(k,m,.5)>.025
    p=(1+effect/discordance)*.5
    conditional=binom.cdf(k,m,p)+binom.sf(m-k-1,m,p)
    return float(conditional@binom.pmf(m,n,discordance))
def scenario():
    counts=read(OUT/'extension.json')
    slots={k:r['regressions']for k,r in counts.items()}
    for rec in read(OUT/'queues.json'):
        if rec['method']=='conf':slots[rec['pair']+'_'+rec['mask']]=rec['events']
    local=OUT/'midv_aggregates.json'
    if local.exists() and 'expansion' in read(local):slots['private_event_ids']=read(local)['expansion']['event_ids']
    return [dict(arm=k,n=n,discordance=d,alpha=.05,actual_size=exact(n,d,0),gain=.10,power=exact(n,d,.10))
            for k,n in slots.items() for d in (.20,.40,.60)]
if __name__=='__main__':save(OUT/'planning.json',scenario())
