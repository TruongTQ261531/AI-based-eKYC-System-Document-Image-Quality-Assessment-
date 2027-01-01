"""Planning-only conditional exact paired-event power.
No raw observations are generated; d is the observed discordance rate on S38/S39.
Assumes independent fixed regression-event selection indicators (not clustered queues).
"""
from math import comb
from functools import lru_cache
import csv, sys

@lru_cache(None)
def critical(m):
    cumulative = 0.0
    for k in range(m // 2 + 1):
        cumulative += comb(m, k) * 0.5**m
        if cumulative > 0.025 + 1e-15:
            return k - 1
    return m // 2

@lru_cache(None)
def tail(m, p):
    return sum(comb(m,k)*(p**k*(1-p)**(m-k)+p**(m-k)*(1-p)**k)
               for k in range(critical(m)+1))

def power(n, d, delta):
    assert 0 <= abs(delta) <= d <= 1
    p = (d + delta)/(2*d)
    return sum(comb(n,m)*d**m*(1-d)**(n-m)*tail(m,p) for m in range(n+1))

def rows():
    for label, d in [('S_to_M', 34/83), ('M_to_S', 30/77)]:
        minimum = next(n for n in range(1, 600) if power(n,d,.1) >= .8)
        assert power(minimum-1,d,.1)<.8
        for n in sorted({24,35,77,83,100,200,304,450,minimum-1,minimum}):
            null = power(n,d,0)
            assert null <= .05+1e-10
            yield [label, format(d,'.9f'), n, format(power(n,d,.10),'.9f'),
                   format(power(n,d,.20),'.9f'), format(null,'.9f'), minimum]

if __name__ == '__main__':
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['observed_pair','assumed_discordance','independent_regressions_R',
                  'power_10pp','power_20pp','null_rejection_rate','min_R_for_80pct_10pp'])
    out.writerows(rows())
