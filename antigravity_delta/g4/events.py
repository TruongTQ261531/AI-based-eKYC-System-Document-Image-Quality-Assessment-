"""Keep only finished log blocks and compare every log entry with its raw record."""
from pathlib import Path
import datetime as dt
import sys
from report import HERE,EXPECTED_ORDER,order,ref_weights,validate_block,digest,read


def check(log, receipts, observations):
    lines=iter(log.splitlines())
    for receipt in receipts:
        b=receipt['block']
        mode=receipt['mode']
        additional=mode=='additional'
        start=next(lines)
        timestamp,*event=start.split(' ')
        assert event==['BEGIN',mode,str(b)]
        assert dt.datetime.fromisoformat(timestamp)<dt.datetime.fromisoformat(receipt['end'])
        rows=[x for x in observations if (('slot' not in x)==additional and x['block']==b)]
        for r in sorted(rows,key=lambda x:order(b).index(x['policy'])):
            k=r['policy']
            if additional:
                assert next(lines)==f'{b} {k}'
            else:
                assert next(lines)==f"start {b} {r['slot']} {k}"
                value=r.get('wall',r.get('fields'))
                assert next(lines)==f'done {b} {k} {value}'
        assert next(lines)==f"{receipt['end']} COMPLETE {mode} {b}"
    assert next(lines,None) is None


def export(folder, log):
    ref=ref_weights()
    receipts=[]
    rows=[]
    for mode in ('primary','additional'):
        for b in EXPECTED_ORDER:
            p=folder/f'{mode}-{b:02}.json'
            if not p.exists():break
            receipt=read(p)
            assert receipt['same_boot_checked'] and (receipt['mode'],receipt['block'])==(mode,b)
            current=[]
            for name,h in sorted(receipt['files'].items()):
                assert Path(name).name==name
                q=folder/'records'/name
                assert digest(q.read_bytes())==h
                current.append(read(q))
            current.sort(key=lambda x:order(b).index(x['policy']))
            validate_block(current,b,ref,mode=='additional')
            rows.extend(current)
            receipts.append(receipt)
        if len(receipts)<10:break
    assert receipts
    last=receipts[-1]
    lines=log.read_text().splitlines()
    end=lines.index(f"{last['end']} COMPLETE {last['mode']} {last['block']}")
    out='\n'.join(lines[:end+1])+'\n'
    check(out,receipts,rows)
    old=HERE/'events.txt'
    if old.exists():assert out.startswith(old.read_text()),'Conflicting run log'
    old.write_text(out)
    print('Verified complete process blocks',len(receipts))


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    if len(sys.argv)==3:export(*map(Path,sys.argv[1:]))
    else:
        record=read(HERE/'run.json')
        check((HERE/'events.txt').read_text(),record['receipts'],record['observations'])
        print('All recorded log entries match the corresponding measurements')
