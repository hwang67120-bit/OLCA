"""Local comparison only. Never transfers prompts, examples, case values, references or assessment material."""
from pathlib import Path
import sys,csv,itertools,ast,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from reserve import refs_of,grams,overlap,reserves
from collections import Counter

def main(extra,data,out,ui,restored=None):
    trusted=BASE/'draft-03'
    approved=read(trusted/'draft.json')
    training=check_source()
    for file,h in approved['source'].items():
        assert sha(BASE/'private'/file)==h
    import novel,change,wording
    functions={k:f for k,_,f,_ in novel.N+change.D+wording.P}
    functions.update({k:f for k,(_,f,_) in training.items()})
    rng=random.Random(1312)
    X=[[rng.randint(-6,6) for _ in range(rng.randint(1,9))] for _ in range(128)]
    X+=[[a]*k for k in [1,2,4] for a in range(-2,3)]
    X+=[list(t) for t in itertools.product([-2,-1,0,1,2],repeat=3)]
    def evaluate(m,x):
        a=m['rules']
        if len(a)==2:
            y=functions[a[0]](x)
            return functions[a[1]](y) if y else []
        f=functions[m['key']]
        return f(x,m['variant']==2) if m['axis']=='change' else f(x)
    def form(s):
        return {(x[2],x[3]) for x in s['cases']}
    registry=[]
    seen=set()
    compositions={}
    words={}
    for split in ('train','dev','final'):
        folder=trusted/split
        assert sha(folder/'sha256.json')==approved['splits'][split]['hash']
        hashes=read(folder/'sha256.json')
        for f,h in hashes.items():assert sha(folder/f)==h
        fixtures={s['name']:form(s) for s in read(folder/'specs.json')}
        for r in read(folder/'manifest.json'):
            if r['axis']=='compose':compositions[r['id']]=r['rules']
            if r['kind']=='list' and not restored:continue
            if restored and split=='train' and r['id'] in restored:continue
            registry.append((r['id'],r['kind'],[evaluate(r,x[:]) for x in X],fixtures[r['task']],grams(r['rule'])))
            words[r['id']]=r['rule']
        ui.checked(split,'봉인된 파일 해시 확인 · 오프라인 대조',True)
    for f in (ROOT/'coding-tasks-v2').glob('python-*'):
        text=(f/'task.md').read_text(encoding='utf8').splitlines()[0]
        cases=[s.split('\t') for s in (f/'cases.tsv').read_text(encoding='utf8').splitlines()]
        registry.append((f.name,None,[],form({'cases':cases}),grams(text)))
    for r in read(ROOT/'experiments/coding-memory-stage9-2027-01-01/holdout.json'):
        registry.append((r['name'],None,[],form(r),grams(r['requirement'][0])))
    family=read(data/'slots.json')
    used=set(family.values())
    tr=read(TRAIN/'manifest.json')
    constituents={m['key']:m['id'] for m in tr}
    missing={constituents[k] for v in compositions.values() for k in v if constituents[k] not in used}
    missing_sets=sum(not all(constituents[k] in used for k in v) for v in compositions.values())
    refs=refs_of()
    sp={s['name']:form(s) for s in read(extra/'source/specs.json')}
    rows=[]
    candidates=read(extra/'source/manifest.json')
    if restored:
        candidates+=[m for m in tr if m['id'] in restored]
        refs.update(training)
        sp.update({s['name']:form(s) for s in read(TRAIN/'specs.json')})
    for m in candidates:
        if m['id'] not in used:continue
        rid=m['id']
        v=[json.loads(ref(refs[m['key']],x)) for x in X]
        c=sp[m['task']]
        g=grams(m['rule'])
        for key,kind,y,cases,h in registry:
            sim=overlap(g,h)
            same=sum(a==b for a,b in zip(v,y))/len(X) if kind==m['kind'] else 0
            common=len(cases & c)
            if sim>=.245 or same>=.92 or common>=4:
                rows.append([rid,key,round(sim,4),round(same,4),common])
            assert sim<1 and same<1 and common<18,(rid,key)
        registry.append((rid,m['kind'],v,c,g))
        ui.checked(rid,'268개 동작 · 문장 · 기존 사례 대조',True)
    print('review alerts',rows,'missing direct',sorted(missing),'combos',missing_sets,len(compositions),flush=True)
    result=dict(flags=rows,missingDirect=sorted(missing),partialCompositions=missing_sets,compositions=len(compositions))
    write(out/'review.json',result)
    with (out/'review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['예비 문제','학습 요구사항','가까운 항목','문장 유사도','동작 일치율','공통 사례 수'])
        for m in candidates:
            if m['id'] not in used:continue
            flags=[r for r in rows if r[0]==m['id']]
            for row in (flags or [[m['id'],'없음','','','']]):
                w.writerow([row[0],m['rule'],*row[1:]])
    ui.checked('분할 검토',f'기준 이상 {len(rows)}쌍 · 동일 동작 0',True)
if __name__=='__main__':
    out=LAB/sys.argv[3]
    out.mkdir()
    file=LAB/sys.argv[2]/'replacement.json'
    restored=read(file)['selected'] if file.exists() else None
    with live_job('14단계 · 학습 문제 분할 검수','격리된 로컬 대조 · 모델 요청 없음',44,out/'live.json') as ui:
        main(LAB/sys.argv[1],LAB/sys.argv[2],out,ui,restored)
