"""Cost of repeated joins vs direct bidirectional walk on the same resident index."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bench import *
def learn(seed):
    rng=Random(seed+173)
    out=[]
    # Independent synthetic held-out triples with anonymous IDs, ordered scores
    # or a neighbourhood relation on the integers. No answers from bench.py.
    for name in ['R0','R1']:
        train=set(); valid=[];base=-1
        for j in range(103):
            while True:
                a,b,c=rng.sample(range(100),3)
                if name=='R0': test=lambda x,y:x>y
                else:test=lambda x,y:abs(x-y)<20
                if test(a,b) and test(b,c) and (j>=3 or test(a,c)):break
            x,y,z=base,base-1,base-2;base-=3
            if j<3:train.update([(x,y),(y,z),(x,z)])
            else:valid.append(({(x,y),(y,z)},None if j%10==0 else {(x,z):test(a,c)}))
        support=sum((x,z) in train for x,y in train for b,z in train if b==y)
        ok=bad=missing=0
        for pairs,label in valid:
            pred={(x,z) for x,y in pairs for b,z in pairs if b==y}
            assert len(pred)==1
            if label is None:missing+=1
            elif label[pred.pop()]:ok+=1
            else:bad+=1
        accepted=support>=3 and ok>=80 and bad==0
        out.append(dict(seed=seed,rel=name,support=support,ok=ok,bad=bad,missing=missing,accepted=accepted))
    assert out[0]['accepted'] and not out[1]['accepted']
    return out
def stress():
    out=Path("run02")
    out.mkdir()
    rows=[];rulesets=[];times=[]
    for i,seed in enumerate(SEEDS):
        for j,kind in enumerate(['sparse','hub']):
            src=Path('run01')/f'{seed}_{kind}.bin'
            data=np.fromfile(src,dtype='<i4',count=20000).reshape(-1,2)
            qs=questions(data,range(18),seed)
            base=Graph('both')
            build,_=base.append(src,10000,0)
            changes={}
            for x,z,a in qs:
                if a:changes.setdefault(x//V,(x,list(base.f[x])))
            changes=list(changes.values())
            targets={x for x,_ in changes}
            for regime in ['stable','edits']:
                engines=[Graph('both'),Graph('reuse')]
                for g in engines:g.f,g.r=base.f,base.r
                t=clock();decision=learn(seed);check=ms(t)
                if regime=='stable' and j==0:rulesets+=decision
                totals={'both':0,'reuse':check}
                for turn in range(1,33):
                    # Apply a shared edit once and charge both strategies the same time.
                    update=0;revoked=0;evict=0
                    if regime=='edits' and turn>1:
                        update,_=base.edit(changes,turn%2==1)
                        t=clock()
                        for a,_ in changes:revoked+=len(engines[1].cache.pop(a//V,{}))
                        evict=ms(t)
                    for g in engines[::(-1 if (turn+i+j)%2 else 1)]:
                        tg=[];errors=ans=hits=miss=0
                        for x,z,a in qs:
                            t=clock()
                            v,raw,derived,h,m=g.ask(x,z)
                            tg.append(clock()-t)
                            hits+=h;miss+=m;ans+=v
                            errors+=int(v!=bool(a and not (regime=='edits' and turn%2==0 and x in targets)))
                        audit=0
                        if turn==32 and g.method=='reuse':
                            t=clock();proofs=g.audit();audit=ms(t)
                        latency=sum(tg)/1e6
                        extra=evict if g.method=='reuse' else 0
                        totals[g.method]+=latency+extra+update+audit
                        rows.append(dict(seed=seed,graph=kind,regime=regime,turn=turn,method=g.method,
                            n=len(qs),answered=ans,errors=errors,build_shared_ms=build,rule_check_ms=(check if g.method=='reuse' and turn==1 else 0),
                            query_ms=latency,hits=hits,misses=miss,common_edit_ms=update,invalidate_ms=extra,
                            entries_evicted=revoked if g.method=='reuse' else 0,audit_ms=audit,net_ms=totals[g.method],
                            median_us=np.median(tg)/1e3,p95_us=np.percentile(tg,95)/1e3))
                        times.append(tg)
                if regime=='edits':base.edit(changes,True)
                print(now(),kind,seed,regime, {k:round(v,2) for k,v in totals.items()},flush=True)
    save(out/'paired.csv',rows);save(out/'rule_validation.csv',rulesets)
    np.save(out/'latency_ns.npy',np.asarray(times,dtype=np.int64))
    print('errors',sum(r['errors'] for r in rows))
if __name__=='__main__':stress()
