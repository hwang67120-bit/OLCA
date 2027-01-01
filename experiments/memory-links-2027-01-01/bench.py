"""OLCA standalone structured input pilot. No OLCA, model or network dependency."""
from pathlib import Path
from random import Random
import sys, subprocess, gc, csv, json, time, math, platform, hashlib
from collections import defaultdict, Counter
from time import perf_counter_ns as clock
import psutil, numpy as np
from datetime import datetime
W, V, E = 32, 288, 512
SIZES = (10_000, 100_000, 1_000_000)
SEEDS = (101,202,303,404,505)
METHODS = ['forward','both','jump','reuse']
P = psutil.Process()
def now(): return datetime.now().astimezone().isoformat(timespec="seconds")
def ms(t):return (clock()-t)/1e6
def edge_stream(rng, hub, blocks):
    for block in range(blocks):
        for layer in range(8):
            base=block*V+layer*W
            for i in range(W):
                k=(14 if i==0 else 1 if i<=12 else 2) if hub else 2
                targets=[]
                if hub and i%2==1: targets.append(0)
                while len(targets)<k:
                    z=rng.randrange(W)
                    if z not in targets: targets.append(z)
                for j in targets: yield base+i,base+W+j
def rules(seed):
    # Synthetic observations distinct from all benchmark nodes; learn the join
    # pattern from three positive demonstrations for each anonymous relation.
    rng=Random(seed)
    logs=[]
    for rel in ('R0','R1'):
        ids=rng.sample(range(-9999999,-1),309)
        demo=[tuple(ids[i:i+3]) for i in (0,3,6)]
        obs={(x,y) for a,b,c in demo for x,y in [(a,b),(b,c),(a,c)]}
        support=sum(1 for a,b in obs for u,c in obs if u==b and (a,c) in obs)
        checks=Counter()
        for i in range(3,103):
            a,b,c=ids[i*3:i*3+3]
            premises={(a,b),(b,c)}
            # Independent held-out observations: missing labels never treated as failures.
            observed=None if i%10==0 else (rel=='R0' or i%4!=0)
            if (a,b) in premises and (b,c) in premises:
                checks['unknown' if observed is None else 'match' if observed else 'counter']+=1
        logs.append(dict(relation=rel,support=support,**checks,accepted=bool(support>=3 and checks['match']>=80 and not checks['counter'])))
    assert [x['accepted'] for x in logs]==[True,False]
    return logs
def truth(edges,b):
    # Independent, exhaustive bit-mask DP from the raw file. No index or memo input.
    links=[[] for _ in range(V)]
    for x,z in edges[b*E:(b+1)*E].tolist():links[x-b*V].append(z-b*V)
    table=[1<<i for i in range(V)]
    for x in range(V-1,-1,-1):
        for z in links[x]:table[x]|=table[z]
    return table
def questions(edges,blocks,seed):
    r=Random(seed)
    q=[]
    for b in blocks:
        reach=truth(edges,b)
        for depth in [4,6,8]:
            # Unknown pairs sampled from same component and same layer gap.
            pairs={True:[],False:[]}
            for i in range(W):
                for j in range(depth*W,depth*W+W):
                    ok=bool(reach[i]&(1<<j))
                    pairs[ok].append((b*V+i,b*V+j,ok))
            for ok,n in ((True,20),(False,10)):
                q.extend(r.sample(pairs[ok],n))
    r.shuffle(q)
    return q
class Graph:
    def __init__(self,method):
        self.method=method
        self.f=[];self.r=[]
        self.cache=defaultdict(dict)
        self.setup=0
    def append(self,src,n,offset):
        t=clock()
        with src.open("rb") as f:
            f.seek(offset*8)
            pairs=np.fromfile(f,dtype='<i4',count=2*(n-offset)).reshape(-1,2)
        assert len(pairs)==n-offset
        read=ms(t)
        size=math.ceil(n/E)*V
        self.f.extend([] for _ in range(size-len(self.f)))
        if self.method!='forward':self.r.extend([] for _ in range(size-len(self.r)))
        fwd,rev=self.f,self.r
        if self.method=='forward':
            for a,b in pairs.tolist():fwd[a].append(b)
        else:
            for a,b in pairs.tolist():
                fwd[a].append(b);rev[b].append(a)
        del pairs
        dt=ms(t)
        self.setup+=dt
        return dt,read
    def ask(self,x,z):
        # The layer is metadata. Unreachable does not imply false.
        gap=z//W-x//W
        left={x};right={z}
        seen=derived=hit=miss=0
        method=self.method
        fast=method in ('jump','reuse')
        while gap and left and right:
            backwards=method!='forward' and len(right)<len(left)
            side,other,adj=(right,left,self.r) if backwards else (left,right,self.f)
            step=2 if fast and gap>2 else 1
            new=set()
            for a in side:
                if step==1:dest=adj[a]
                else:
                    # Proof key = block, orientation, source; value maps each
                    # two-hop endpoint to its witness. No final query pair saved.
                    key=(backwards,a)
                    memo=self.cache[a//V] if method=='reuse' else None
                    dest=memo.get(key) if memo is not None else None
                    if dest is None:
                        miss+=1; dest={}
                        for mid in adj[a]:
                            seen+=1
                            for end in adj[mid]:
                                seen+=1
                                dest.setdefault(end,mid)
                        if memo is not None:memo[key]=dest
                    else:hit+=1
                for b in dest:
                    if step==1:seen+=1
                    else:derived+=1
                    if b in other:return True,seen,derived,hit,miss
                    new.add(b)
            if backwards:right=new
            else:left=new
            gap-=step
        return False,seen,derived,hit,miss
    def edit(self,changes,restore):
        t=clock()
        removed=0
        for a,targets in changes:
            for z in targets:
                if restore:self.f[a].append(z)
                else:self.f[a].remove(z)
                if self.r:
                    if restore:self.r[z].append(a)
                    else:self.r[z].remove(a)
            removed+=len(self.cache.pop(a//V,{}))
        return ms(t),removed
    def audit(self):
        count=0
        for memo in self.cache.values():
            for (rev,a),targets in memo.items():
                idx=self.r if rev else self.f
                for z,mid in targets.items():
                    assert mid in idx[a] and z in idx[mid] and abs(z//W-a//W)==2
                    count+=1
        return count
def batch(g,qs,phase,info,rows,changed=None):
    samples=defaultdict(list)
    started=clock()
    for x,z,answer in qs:
        t=clock()
        val,raw,extra,h,m=g.ask(x,z)
        elapsed=clock()-t
        depth=z//W-x//W
        gold=answer and (not changed or x not in changed)
        samples[depth,bool(gold)].append((elapsed,raw,extra,h,m,int(val),int(val!=gold)))
    wall=ms(started)
    for (d,gold),arr in sorted(samples.items()):
        a=np.array(arr,dtype=np.int64)
        ns,raw,extra,h,m,ans,err=map(int,a.sum(axis=0))
        rows.append(dict(**info,phase=phase,depth=d,gold=int(gold),n=len(a),answered=ans,errors=err,
            raw=raw,derived=extra,hits=h,misses=m,query_ms=ns/1e6,median_us=np.median(a[:,0])/1000,p95_us=np.percentile(a[:,0],95)/1000))
    return wall
def save(path,rows):
    with open(path,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]))
        w.writeheader();w.writerows(rows)
def measure(src,seed,topo,method,folder):
    t=clock()
    rulelog=rules(seed) if method in ('jump','reuse') else []
    verify=ms(t) if rulelog else 0
    if rulelog:assert rulelog[0]['accepted']
    g=Graph(method)
    gold_edges=np.memmap(src,mode='r',dtype='<i4',shape=(SIZES[-1],2))
    rows=[];stats=[];offset=0
    old=questions(gold_edges,range(18),seed)
    for n in SIZES:
        gc.collect()
        info=dict(seed=seed,topology=topo,method=method,size=n)
        build,read=g.append(src,n,offset)
        new=old if not offset else questions(gold_edges,range(n//E-18,n//E),seed+n)
        offset=n
        # Stagger small sources over a block. Removing all outgoing facts
        # of each target makes its previously provable endpoints unknown.
        changes={}
        for x,z,a in new:
            if a and x//V not in changes:changes[x//V]=(x,list(g.f[x]))
        assert len(changes)==18
        changed={a for a,targets in changes.values()}
        lost=sum(1 for x,z,a in new if x in changed and a)
        assert lost>=18
        before=len(rows)
        gc.disable()
        for i in range(1,9):
            batch(g,new,'first' if i==1 else f'repeat{i}',info,rows)
        removed,invalid=g.edit(changes.values(),False)
        batch(g,new,'retracted',info,rows,changed)
        added,_=g.edit(changes.values(),True)
        batch(g,new,'restored',info,rows)
        batch(g,old,'old',info,rows)
        gc.enable()
        t=clock(); proof=g.audit(); audit=ms(t)
        peak=P.memory_info().peak_wset/1048576
        stats.append(dict(**info,ingest_ms=build,read_ms=read,total_build_ms=g.setup,
            input_bytes=8*n,rule_ms=verify,delete_ms=removed,restore_ms=added,invalid_entries=invalid,
            audit_ms=audit,proofs=proof,changed=lost,peak_process_mib=peak,errors=sum(r['errors'] for r in rows[before:])))
    prefix=folder/f'{seed}_{topo}_{method}'
    save(str(prefix)+'_batches.csv',rows);save(str(prefix)+'_costs.csv',stats)
    print(now(),seed,topo,method,'bad=',sum(r['errors'] for r in stats),'peak MiB=',int(peak),flush=True)
def run(folder):
    folder.mkdir()
    meta={'start':now(),'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'psutil':psutil.__version__,'seeds':SEEDS,'sizes':SIZES,'runs':[]}
    for i,seed in enumerate(SEEDS):
        for j,topo in enumerate(('sparse','hub')):
            src=folder/f'{seed}_{topo}.bin'
            t=clock()
            data=np.fromiter(edge_stream(Random(seed),topo=='hub',math.ceil(SIZES[-1]/E)),dtype=np.dtype([('x','<i4'),('z','<i4')]),count=SIZES[-1])
            data.tofile(src)
            gen=ms(t)
            del data
            with open(src,'rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
            start=(i*2+j)%4
            order=METHODS[start:]+METHODS[:start]
            meta['runs'].append(dict(seed=seed,topology=topo,sha256=digest,generate_ms=gen,order=order,rule=rules(seed)))
            (folder/'run.json').write_text(json.dumps(meta,indent=2))
            for method in order:
                subprocess.run([sys.executable,'-B',__file__,str(folder),str(seed),topo,method],check=True)
    meta['end']=now()
    (folder/'run.json').write_text(json.dumps(meta,indent=2))
    print('complete',now())
if __name__=='__main__':
    folder=Path(sys.argv[1])
    if len(sys.argv)==2:run(folder)
    else:
        _,_,seed,topo,method=sys.argv
        measure(folder/f'{seed}_{topo}.bin',int(seed),topo,method,folder)
