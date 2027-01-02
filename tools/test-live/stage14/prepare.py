"""Build a private judge copy with independent extension tests."""
import ast, io, tarfile, shutil, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *

def prepare(out,src,refs,ui):
    folder=out/'judge'
    shutil.copytree(src/'tasks',folder/'tasks')
    shutil.copyfile(HERE/'TeacherJudge.java',folder/'TeacherJudge.java')
    for row in read(src/'manifest.json'):
        assert row['part']=='train'
        pair=refs[row['key']]
        assert row['rule']==pair[0]
        rnd=random.Random('14-extend-'+row['id'])
        file=lambda l:folder/'tasks'/(l+'-'+row['task'])/'cases.tsv'
        cases=file('java').read_text(encoding='utf8')
        assert cases==file('python').read_text(encoding='utf8')
        seen=set()
        for line in cases.splitlines():
            _,_,x,expected=line.split('\t')
            assert ref(pair,ast.literal_eval(x))==expected
            seen.add(x)
        assert len(seen)==18
        lines=[]
        for i in range(32):
            while True:
                n=2+i%8
                x=[rnd.randint(-6,6) for j in range(n)]
                if 8<=i<16:x[-1]=x[0]
                if 16<=i<24:x[rnd.randrange(n)]=0
                if i>=24:x=[rnd.randint(-2,2) for j in range(n)]
                if str(x) not in seen:break
            seen.add(str(x))
            lines.append('extra-%d\tholdout\t%s\t%s'%(i,x,ref(pair,x)))
        for l in ['java','python']:
            file(l).write_text(cases.rstrip()+'\n'+'\n'.join(lines)+'\n',encoding='utf8',newline='\n')
        ui.checked(row['id'],'학습 전용 · 두 기준 계산 일치 · 기존 18 + 추가 32')
    hashes={p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob('*')) if p.is_file()}
    write(folder/'hashes.json',hashes)
    ui.phase('노트북 격리 판정 사본과 버전 확인')
    info=api()
    print(info,flush=True)
    assert remote('git rev-parse HEAD; git diff |sha256sum; docker image inspect "$OLCA_JUDGE_IMAGE_ID" --format "{{.Id}}"').split()==['be9b24e9b48c6096e58fc4bf6ea3890acac12065','3954c30720136e8e72384a6fc2ff712ae0487fb5fbdc4a39e9477fcdc5fe5b2d','-',IMAGE]
    ui.checked('Qwen 7B · Docker','모델 digest · 실행기 변경 해시 · 이미지 ID 일치')
    assert out.name.isalnum()
    work='../stage14-'+out.name
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w:gz') as tar:
        for n in [*hashes,'hashes.json']:tar.add(folder/n,arcname=n)
    remote('umask 077; mkdir '+work+'; tar xzf - -C '+work,buf.getvalue())
    check="""import json,hashlib,pathlib
h=pathlib.Path("hashes.json")
assert hashlib.sha256(h.read_bytes()).hexdigest()==%r
for n,v in json.loads(h.read_text()).items():assert hashlib.sha256(pathlib.Path(n).read_bytes()).hexdigest()==v
"""%sha(folder/'hashes.json')
    remote("cd "+work+"; /usr/bin/python3.12 -B -c "+shlex.quote(check))
    ui.checked('학습용 파일 전송',f'{len(hashes)}개 파일 SHA-256 일치')
    cp="""cp=$(sed -n 's/^CODING_CLASSPATH=//p' ../classpath.txt); test -n "$cp"; """
    remote(cp+'javac -encoding UTF-8 -cp "$cp" '+work+'/TeacherJudge.java')
    ui.checked('교사 판정 연결','Java 판정 연결부 컴파일 완료')
    write(out/'ready.json',dict(info=info,work=work,files=sha(folder/'hashes.json'),image=IMAGE))

if __name__=='__main__':
    out=LAB/sys.argv[1]
    out.mkdir(parents=True,exist_ok=False)
    with live_job('14단계 · 학습 자료 검증','학습 전용 100문제군 · 기준 계산 및 고정 판정기',103,out/'live.json') as ui:
        prepare(out,TRAIN,check_source(),ui)
