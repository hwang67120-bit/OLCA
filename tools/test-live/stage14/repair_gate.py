"""Check the new roster, source revisions, fresh probes and overlap without calling the model."""
from pathlib import Path
import sys,ast
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from repair_prepare import *
from olca_ml.training.train_lora import read_examples

def run(data,review,check,again,diagnosis,out,ui):
    old=baseline()
    new=read(data/'slots.json')
    patch=read(data/'replacement.json')
    selected=patch['selected']
    assert len(new)==100==len(set(new.values()))
    assert set(selected)=={new[i] for i in old if new[i]!=old[i]}
    assert set(patch['missing'])==set(KEYS)-selected.keys()
    assert all(old[str(int(k[1:]))]==v for k,v in selected.items())
    assert all(sha(data/k)==v for k,v in read(data/'sha256.json').items())
    ui.checked('보존 및 해시','기존 data02와 새 자료 · 전체 파일 일치')
    events=read(REPAIR/'teacherset1/index.json')
    qa=read(again/'results.json')
    accepted={r['task']:r for r in events if r['decision']=='ACCEPT'}
    assert all(r['painted'] and r['chunks'] for r in events)
    assert {r['sourceRun'] for r in qa if r['ok']}=={r['run'] for r in accepted.values()}
    orig_runs={r['run'] for r in read(LAB/'orig01/teacher/index.json')}
    assert not orig_runs.intersection(r['run'] for r in events)
    stats={}
    examples=read_examples(data/'A')
    active={e['taskId']:e for e in examples}
    assert Counter(e['language'] for e in examples)==dict(java=100,python=100)
    for k in KEYS:
        stats[k]={}
        for lang in ('java','python'):
            tid=lang+'-unit-'+k.lower()+'-1'
            hist=[v for v in events if v['task']==tid]
            assert [v['attempt'] for v in hist]==list(range(1,len(hist)+1)) and 1<=len(hist)<=3
            stats[k][lang]=[h['decision'] for h in hist]
            if k in selected:
                assert active[tid]['sourceRun']==accepted[tid]['run']
                assert active[tid]['bodySha256']==accepted[tid]['bodyHash']
            else:assert tid not in active
        ui.checked(k,'새 응답 및 독립 판정 일치 · '+('두 언어 반영' if k in selected else '예비 문제 유지'))
    deltas={}
    for label in 'ABC':
        rows=read_examples(data/label)
        prev=read_examples(OLD/label)
        tokens=read(data/label/'tokens.json')
        assert len(rows)==len(tokens)==len(prev)==len({r['promptHash'] for r in tokens})
        assert len(rows)==len({r['taskId'] for r in rows})
        assert max(v['total'] for v in tokens)<=1024
        if label=='A':assert sum(x!=y for x,y in zip(rows,prev))==2*len(selected)
        else:assert rows[::2]==examples
        deltas[label]=dict(idsChanged=sum(x['taskId']!=y['taskId'] for x,y in zip(rows,prev)),
                           entriesChanged=sum(x!=y for x,y in zip(rows,prev)))
        ui.checked(label,'자료 읽기 · 예시 ID 및 문항 해시 중복 없음')
    direct=read(data/'audit.json')
    used={tuple(x) for item in direct for x in item['inputs']}
    assert len(used)==240 and all(set(m['options'])<=set(new.values()) for m in direct)
    challenge_inputs=set()
    for p in (again/'judge/tasks').glob('java-*/cases.tsv'):
        challenge_inputs.update(tuple(ast.literal_eval(line.split('\t')[2])) for line in p.read_text().splitlines())
    assert not used.intersection(challenge_inputs)
    changes=Counter()
    for x,y in zip(read(OLD/'audit.json'),direct,strict=True):
        if x['id']!=y['id']:changes['replacedTask']+=1
        elif not set(x['options'])<=set(new.values()):changes['replacedOption']+=1
        elif any(tuple(v) in challenge_inputs for v in x['inputs']):changes['newProbe']+=1
        elif x==y:changes['identical']+=1
        else:changes['other']+=1
    if data.name=='data04':
        assert not changes['other']
        assert read(LAB/'data03/slots.json')==new
        assert sha(LAB/'data03/A/examples.jsonl')==sha(data/'A/examples.jsonl')
    ui.checked('보조 문항','추가 판정 입력과도 겹침 없음 · 선택지 출처 일치')
    approved=read(BASE/'draft-03/draft.json')
    names={r['key']:r['id'] for r in read(TRAIN/'manifest.json')}
    coverage={}
    needed=set()
    for split in ('dev','final'):
        folder=BASE/'draft-03'/split
        assert sha(folder/'sha256.json')==approved['splits'][split]['hash']
        assert all(sha(folder/k)==v for k,v in read(folder/'sha256.json').items())
        inputs={tuple(ast.literal_eval(c[2])) for m in read(folder/'specs.json') for c in m['cases']}
        assert not used&inputs
        comps=[{names[k] for k in m['rules']} for m in read(folder/'manifest.json') if m['axis']=='compose']
        needed.update(*comps)
        coverage[split]={k:sum(q<=set(d.values()) for q in comps) for k,d in [('old',old),('new',new)]}
        coverage[split]['total']=len(comps)
        ui.checked(split,'봉인 확인 · 보조 사례와 겹침 없음 · 단독 과제 대조')
    assert needed-set(new.values())==set(patch['missing'])
    sep=read(review/'review.json')
    assert sep['missingDirect']==patch['missing']
    assert sep['partialCompositions']==sum(c['total']-c['new'] for c in coverage.values())
    assert all(r[0] in selected for r in sep['flags'])
    assert all(r[2]>=.245 and r[3]<.92 and r[4]<4 for r in sep['flags'])
    logfiles=[REPAIR,REPAIR/'teacherset1',again,diagnosis,data,review,check]
    live={p.name:read(p/'live.json') for p in logfiles}
    assert all(v['ok'] and not v['disconnects'] and not v['missingDisplay'] for v in live.values())
    metrics=dict(before=sha(OLD/'sha256.json'),after=sha(data/'sha256.json'),coverage=coverage,missing=patch['missing'],auxiliary=dict(changes),
        flags=len(sep['flags']),totalPrimitives=len(needed),outcomes=Counter(r['decision'] for r in events),
        displays=len(events),challenge=len(qa),deltas=deltas)
    print(metrics,flush=True)
    write(out/'summary.json',metrics)
    write(out/'outcomes.json',stats)
    write(out/'sessions.json',live)
    ui.checked('실시간 기록','생성 스트림 및 검수 화면 표시 확인')
if __name__=='__main__':
    dirs=[LAB/f for f in sys.argv[1:]]
    dirs[-1].mkdir()
    with live_job('14단계 보완 · 최종 대조','연산 단독 예시 · 분할 · 판정 이력 · LIVE 기록',18,dirs[-1]/'live.json') as ui:
        run(*dirs,ui)
