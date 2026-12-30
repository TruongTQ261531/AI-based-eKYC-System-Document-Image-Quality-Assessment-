"""Paired fixed-window and independent MRZ line reads on the S23 test passports."""
from common import run,core,Path,sys,HERE,BASE,json
from probe_scores import canon,check_digit

# Same coordinates on both views. Line 2 located by unlabelled image gradients
# on the first four IDs of each template. No tuning on test transcriptions.
BANDS={'aze':(591,634),'lva':(608,651),'srb':(601,650)}


def audit(root,cache,output):
    run.prepare(root)
    run.setup(root)
    replay=run.replay
    replay.fetch(cache,False)
    gt=(cache/'labels').read_text().split()
    assert len(gt)==48 and replay.digest(''.join(' '.join(gt[i:i+3])+'\n' for i in range(0,48,3)).encode())==replay.PINS['labels']
    frozen=json.loads((BASE/'results/midv_scores.json').read_bytes())
    results=[]
    for i in range(12,48):
        kind=list(replay.WINDOWS)[i%3]
        a,b,c,d=replay.WINDOWS[kind]
        top,bot=BANDS[kind]
        for m,mode in enumerate(('photo','scan_upright')):
            page=replay.warp(cache,mode,kind,1+i//3)
            obs=frozen[4*i+2*m]
            for k,e in enumerate(run.engines):
                read=lambda x:core.norm_text(e.text_rec([x])[0][0][0])
                visible=read(page[b:d,a:c].copy())
                assert (visible==gt[i])==obs['ok'][k]
                line=canon(read(page[top:bot,26:974].copy()))
                usable=(len(line)==44 and line[9] in '0123456789' and check_digit(line[:9]) is not None)
                valid=usable and check_digit(line[:9])==int(line[9])
                same=valid and line[:9]==canon(visible).ljust(9,'<')
                right=valid and line[:9]==canon(gt[i]).ljust(9,'<')
                results.append([2*(i-12)+m,k,int(visible==gt[i]),int(canon(visible)==canon(gt[i])),
                                int(usable),int(valid),int(same),int(right)])
    assert len(results)==144
    with output.open('x') as out:
        json.dump(results,out)
        out.write('\n')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    audit(*map(Path,sys.argv[1:]))
