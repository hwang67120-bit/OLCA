"""Choose one new train-only reserve per outstanding pair, in fixed order."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from reserve import reserves
from collections import Counter

def complete(folder):
    index=read(folder/'index.json')
    totals=Counter(r['task'].split('-')[2].upper() for r in index if r['decision']=='ACCEPT')
    return {k for k,v in totals.items() if v==2}

def allocation(out):
    filled={int(r[1:]):r for r in complete(LAB/'orig01/teacher')}
    tried=set()
    for p in sorted(out.glob('set[0-9].json')):
        choices=read(p)['chosen']
        assert not tried.intersection(choices)
        tried.update(choices)
        valid=complete(out/('teacher'+p.stem))
        assert valid<=set(choices)
        for v in valid:
            slot=choices[v]
            assert slot not in filled
            filled[slot]=v
    return filled,tried

def choose(out,key,ui):
    filled,tried=allocation(out)
    missing=sorted(set(range(100))-set(filled))
    ui.checked('언어 쌍 대조',f'확정 후보 {len(filled)} · 보충 대상 {len(missing)}')
    flags=read(out/'review.json')
    skip={r[0] for r in flags if r[2]>=.245 or r[3]}|{'T0052'}
    normal=iter(k for k,_,_,_ in flags if k not in tried|skip and int(k[1:])<60)
    covers={i:'T%04d'%(60+n) for n,i in enumerate(reserves.COVER)}
    chosen={}
    for i in missing:
        rid=covers.get(i)
        if not rid or rid in tried|skip:
            rid=next(normal,None)
        if rid is None:break
        chosen[rid]=i
    assert 0<len(chosen)<=len(missing)
    print('filled',len(filled),'missing',missing,'excluded',sorted(skip),'chosen',chosen,flush=True)
    write(out/(key+'.json'),dict(chosen=chosen,excluded=sorted(skip)))
    ui.checked('예비 문제 선정',f'중복·유사 후보 제외 · {len(chosen)}문제군',True)

if __name__=='__main__':
    out=LAB/sys.argv[1]
    key=sys.argv[2]
    with live_job('14단계 · 예비 문제 배정','통과한 쌍과 미완성 쌍 구분',2,out/(key+'-live.json')) as ui:
        choose(out,key,ui)
