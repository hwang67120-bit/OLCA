"""Offline aggregate-only gate, separate from teacher and training. Does not evaluate any model."""
from pathlib import Path
import sys,ast
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from collections import Counter

def verify(out,ui):
    data=LAB/sys.argv[2]
    checks=read(data/'sha256.json')
    assert all(sha(data/f)==h for f,h in checks.items())
    sel=set(read(data/'slots.json').values())
    orig=read(TRAIN/'manifest.json')
    names={r['key']:r['id'] for r in orig}
    audit=read(data/'audit.json')
    used={tuple(x) for v in audit for x in v['inputs']}
    assert len(used)==240
    before=LAB/'data01'
    prior=read(before/'sha256.json')
    changed=[n for n,h in checks.items() if h!=prior[n]]
    assert all(sha(before/f)==h for f,h in prior.items())
    assert set(changed)-{'slots.json'}=={'B/examples.jsonl','B/tokens.json','summary.json'}
    def records(d):
        return [json.loads(s) for s in (d/'B/examples.jsonl').read_text(encoding='utf8').splitlines()]
    old,new=records(before),records(data)
    assert len(old)==len(new)==400
    corrected=0
    for a,b in zip(old,new):
        if a!=b:
            assert a['axis'] in ('H1','H2')
            a['user']=a['user'].replace('반환 대상을 고르고','반환 대상 하나를 고르고').replace('계산 절차을 고르고','계산 절차 하나를 고르고')
            assert a==b
            corrected+=1
    assert corrected==100
    ui.checked('자료','한글 문구만 변경 · 코드와 정답, 보조 입력 240개 일치')
    coverage={}
    seen=set()
    for split in ('dev','final'):
        p=BASE/'draft-03'/split
        sp=read(p/'specs.json')
        inputs={tuple(ast.literal_eval(c[2])) for task in sp for c in task['cases']}
        assert not (used&inputs)
        parts=[{names[k] for k in v['rules']} for v in read(p/'manifest.json') if v['axis']=='compose']
        seen.update(*parts)
        coverage[split]=dict(full=sum(q<=sel for q in parts),partial=sum(not q<=sel for q in parts),all=len(parts))
        ui.checked(split,'보조 입력과 기존 사례의 교집합 · 기본 규칙 단독 과제 포함 확인')
    required=sorted(seen-sel)
    assert required==read(LAB/'review01/review.json')['missingDirect']
    assert read(data/'slots.json')==read(before/'slots.json')
    roles={}
    for k in 'ABC':
        a=read(data/k/'tokens.json')
        assert len(set(r['promptHash'] for r in a))==len(a)
        roles[k]=dict(uniquePrompts=len(a),duplicateTargets=len(a)-len(set(r['targetHash'] for r in a)))
        ui.checked(k,'프롬프트 해시 중복과 출력 해시 반복을 구분')
    orig=LAB/'orig01'
    reserve=LAB/'extra01'
    folders=[orig/'teacher',*sorted(reserve.glob('teacherset*'))]
    events=[r for p in folders for r in read(p/'index.json')]
    decisions=Counter(r['decision'] for r in events)
    passed={r['task'] for r in events if r['decision']=='ACCEPT'}
    final={r['id'] for r in audit}
    assert final<=passed and len(final)==200
    held=read(data/'held.json')
    assert set(held['heldPassed'])==passed-final
    assert set(held['failed'])=={r['task'] for r in events}-passed
    assert all(r['painted'] for r in events)
    ui.checked('요청별 판정','채택 · 짝 미완성 · 소진 기록 · 생성 표시 확인')
    logs=[orig/'live.json',orig/'teacher/live.json',orig/'teacher/resume1.json',reserve/'live.json',
          *reserve.glob('set*-live.json'),*(p/'live.json' for p in folders[1:]),before/'live.json',data/'live.json',LAB/'review01/live.json',LAB/'paired01/live.json',LAB/'gate01/live.json',LAB/'paired02/live.json']
    sessions={p.relative_to(LAB).as_posix():read(p) for p in logs}
    assert all(not s['disconnects'] and not s['missingDisplay'] for s in sessions.values())
    assert sum(not s['ok'] for s in sessions.values())==1
    stats=dict(corrected=corrected,calls=len(events),painted=sum(r['painted'] for r in events),decisions=dict(decisions),coverage=coverage,
               required=required,uniquePrimitiveCount=len(seen),roles=roles,sourceHash=sha(data/'sha256.json'))
    print(stats,flush=True)
    write(out/'live-history.json',sessions)
    write(out/'gate.json',stats)
    ui.checked('기록 대조','세션별 연결 상태 · 생성 화면 표시 · 보류 사유 기록')
if __name__=='__main__':
    out=LAB/sys.argv[1]
    out.mkdir()
    with live_job('14단계 · 최종 확인','중복 입력 · 조합 규칙 · 판정 이력 · LIVE 기록',8,out/'live.json') as ui:
        verify(out,ui)
