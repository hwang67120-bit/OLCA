"""Read only judge metadata over SSH. No case text or model output leaves the host."""
import inspect,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from repair_prepare import *

def summarize():
    import sys,json,ast,hashlib
    from collections import Counter
    from pathlib import Path
    root=Path('../stage14-repair01')
    for run,tid in json.load(sys.stdin):
        a,=[p for p in root.glob('runs-*/'+run+'/attempt-1')]
        cases=json.loads((a/'judge/judge-result.json').read_text())['cases']
        table=(root/'tasks'/tid/'cases.tsv').read_text().splitlines()
        assert len(cases)==len(table)==50
        flags=Counter()
        wrong=[]
        for i,(c,line) in enumerate(zip(cases,table)):
            assert [c[k] for k in ('name','visibility','input','expected')]==line.split('\t')
            if c['passed']:continue
            wrong.append(i)
            flags['public' if i<3 else 'hidden']+=1
            if c['inputMutated']:flags['mutation']+=1
            if c['error']:
                flags['error']+=1
                continue
            if c['actual']==c['expected']:continue
            flags['wrong']+=1
            if not tid.startswith('python-'):continue
            xs=ast.literal_eval(c['input'])
            got=ast.literal_eval(c['actual'])
            want=ast.literal_eval(c['expected'])
            if not isinstance(got,list):continue
            if tid=='python-unit-r0008-1':
                if len(xs)%2:flags['odd']+=1
                if got==want[:-1]:flags['lastMissing']+=1
                if got==want+want[-1:]:flags['lastRepeated']+=1
                if len(got)==len(want):flags['sameSize']+=1
            if tid=='python-unit-r0014-1':
                if len(xs)!=len(set(xs)):flags['duplicate']+=1
                if any(xs.count(x)>2 for x in xs):flags['threePlus']+=1
                if all(x==y or x==0 for x,y in zip(got,want)):flags['zeroInstead']+=1
                if len(got)==len(want):flags['sameSize']+=1
                if got==[0 if k not in xs[:i] else i-xs.index(k) for i,k in enumerate(xs)]:flags['firstInstead']+=1
                if got==[0 if k not in xs[1:i] else i-max(j for j in range(1,i) if xs[j]==k) for i,k in enumerate(xs)]:flags['skipIndexZero']+=1
        print(json.dumps(dict(run=run,task=tid,stats=dict(flags),idxDigest=hashlib.sha256(bytes(wrong)).hexdigest())))

if __name__=='__main__':
    out=LAB/sys.argv[1]
    out.mkdir()
    failures=[e for e in read(REPAIR/'teacherset1/index.json') if e['decision']=='TESTS_FAILED']
    with live_job('14단계 보완 · 판정 실패 대조','기록만 읽기 · 사례와 응답 내용 비공개',1+len(failures),out/'live.json') as ui:
        ui.checked('실패 목록',str(len(failures))+'건 · 재실행 없음')
        script=inspect.getsource(summarize)+'\nsummarize()'
        text=remote('python3.12 -B -c '+shlex.quote(script),json.dumps([(e['run'],e['task']) for e in failures]).encode())
        rows=[json.loads(x) for x in text.splitlines()]
        assert len(rows)==len(failures)
        for e,r in zip(failures,rows):
            assert r['run']==e['run'] and e['private']==r['stats'].get('hidden',0) and e['public']==r['stats'].get('public',0)
            print(r['task'],e['attempt'],r['stats'],r['idxDigest'][:12],flush=True)
            ui.checked(e['task'],'시도 '+str(e['attempt'])+' · 실패 사례 수 및 유형 대조 완료')
        write(out/'counts.json',rows)
