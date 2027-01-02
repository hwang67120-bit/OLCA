"""Verify selected new responses with 50 fresh training-only cases. No new model requests."""
from pathlib import Path
import sys,ast,shutil,tarfile,io
sys.path.insert(0,str(Path(__file__).resolve().parent))
from repair_prepare import *
from teacher import launch,judge

def challenge(out,ui):
    baseline()
    pairs=check_source()
    idx=REPAIR/'teacherset1'
    events=read(idx/'index.json')
    passed=[e for e in events if e['decision']=='ACCEPT']
    assert len(passed)==len(set(r['task'] for r in passed))
    manifest=read(REPAIR/'source/manifest.json')
    assert [m['id'] for m in manifest]==KEYS
    root=out/'judge'
    shutil.copytree(REPAIR/'source/tasks',root/'tasks')
    shutil.copyfile(REPAIR/'judge/TeacherJudge.java',root/'TeacherJudge.java')
    old=read(REPAIR/'judge/hashes.json')
    assert all(sha(REPAIR/'judge'/f)==h for f,h in old.items())
    ui.checked('보완판','판정에 쓴 사본의 원본 해시 대조')
    for m in manifest:
        rng=random.Random('olca14-independent-'+m['id'])
        task=m['task']
        oldfile=REPAIR/'judge/tasks'/('java-'+task)/'cases.tsv'
        seen={tuple(ast.literal_eval(l.split('\t')[2])) for l in oldfile.read_text(encoding='utf8').splitlines()}
        assert len(seen)==50
        lines=[]
        for j in range(50):
            for _ in range(2000):
                n=4+j%6
                x=[rng.randint(-6,6) for _ in range(n)]
                if j<8:x=[x[0]]*n
                elif j<16:x[0]=x[-1]=min(x)
                elif j<24:x[1]=x[2]=x[-1]
                elif j<32:x=[rng.choice([-6,0,6]) for _ in x]
                elif j<40:x.sort(reverse=j%2==0)
                if tuple(x) not in seen:break
            else:raise ValueError(m['id'])
            seen.add(tuple(x))
            y=ref(pairs[m['key']],x)
            lines.append('probe-%d\t%s\t%s\t%s'%(j,'public' if j<3 else 'holdout',x,y))
        assert len(seen)==100
        for lang in ('java','python'):
            f=root/'tasks'/(lang+'-'+task)/'cases.tsv'
            f.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
        ui.checked(m['id'],'추가 입력 50개 · 기존 50개와 중복 없음 · 두 기준 일치')
    hashes={f.relative_to(root).as_posix():sha(f) for f in root.rglob('*') if f.is_file()}
    assert all(h==old[p] for p,h in hashes.items() if not p.endswith('cases.tsv'))
    write(root/'hashes.json',hashes)
    assert out.name.isalnum()
    work='../stage14-'+out.name
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w:gz') as tar:
        for n in [*hashes,'hashes.json']:tar.add(root/n,arcname=n)
    remote('umask 077; mkdir '+work+'; tar xzf - -C '+work,buf.getvalue())
    check="""import json,hashlib,pathlib
h=pathlib.Path("hashes.json")
assert hashlib.sha256(h.read_bytes()).hexdigest()==%r
for n,v in json.loads(h.read_text()).items():assert hashlib.sha256(pathlib.Path(n).read_bytes()).hexdigest()==v
"""%sha(root/'hashes.json')
    remote("cd "+work+"; /usr/bin/python3.12 -B -c "+shlex.quote(check))
    cp="""cp=$(sed -n 's/^CODING_CLASSPATH=//p' ../classpath.txt); test -n "$cp"; """
    remote(cp+'javac -encoding UTF-8 -cp "$cp" '+work+'/TeacherJudge.java')
    ui.checked('판정용 사본','추가 사례와 동일한 판정 도구의 해시 확인')
    proc=launch(work,0)
    results=[]
    try:
        for e in passed:
            tid=e['task']
            d=idx/(tid+'-'+str(e['attempt']))
            raw=(d/'response.txt').read_bytes()
            assert sha(raw)==e['responseHash']
            judged=judge(proc,tid,raw.decode())
            assert judged['status'] not in ('RUN_ERROR','ENV_UNVERIFIABLE')
            body=judged.pop('body',None)
            judged.pop('prompt',None)
            ok=judged['status']=='PASS_FIRST_TRY' and judged['image']==IMAGE and not judged['hardcode'] and body and sha(body)==e['bodyHash']
            judged.update(ok=bool(ok),sourceRun=e['run'],sourceHash=e['responseHash'])
            results.append(judged)
            write(out/(tid+'.json'),judged)
            print('challenge',tid,judged['outcome'],judged['private'],flush=True)
            ui.checked(tid,'새 사례 50개 · '+judged['outcome'],bool(ok))
    finally:
        proc.stdin.close()
        proc.wait(timeout=30)
    write(out/'results.json',results)
    assert all(j['ok'] for j in results)
if __name__=='__main__':
    out=LAB/sys.argv[1]
    out.mkdir()
    count=sum(r['decision']=='ACCEPT' for r in read(REPAIR/'teacherset1/index.json'))
    with live_job('14단계 보완 · 독립 판정','새 입력 50개씩 · 저장된 응답 재판정 · 모델 호출 없음',12+count,out/'live.json') as ui:
        challenge(out,ui)
