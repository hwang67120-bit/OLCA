"""Validate training-only reserve tasks against the stage 12 registry, without opening evaluation files."""
import sys,csv,itertools,re,ast
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from prepare import prepare
sys.path.insert(0,str(LAB))
import reserves

def refs_of():
    return {'extra'+str(i):(r[0],r[3],r[4]) for i,r in enumerate(reserves.R)}

def norm(s):
    return re.sub('[^가-힣a-z]','',s.lower())
def grams(s):
    a=norm(s)
    return {a[i:i+2] for i in range(len(a)-1)}
def overlap(x,y):
    return len(x&y)/max(1,len(x|y))
def pool():
    base=[[0],[1],[-1],[1,2,3],[-1,-1,0,1],[2,1,2],[1,1],[0,0,0],[1,-1],[0,1,0],[2,3,4],[3,0,1,0,3],[1,2,1,2],[1,2,3,3,2,1]]
    rng=random.Random(12011)
    return base+[list(q) for q in itertools.product([-1,0,1],repeat=4)]+[[rng.randint(-6,6) for _ in range(rng.randint(2,9))] for i in range(140)]

def registry(out):
    source=out/'source'
    source.mkdir()
    with (BASE/'draft-03/review.csv').open(encoding='utf-8-sig') as f:original=list(csv.reader(f))[1:]
    assert len(original)==220
    blocked={v[6] for v in original}
    # Separate registry check, before any teacher call. Compare digests only.
    locked=read(BASE/'draft-03/draft.json')['splits']
    for split in ('dev','final'):
        d=BASE/'draft-03'/split
        assert sha(d/'sha256.json')==locked[split]['hash']
        assert sha(d/'manifest.json')==read(d/'sha256.json')['manifest.json']
        blocked.update(m['behaviour'] for m in read(d/'manifest.json'))
    print('distinct locked behaviours',len(blocked),flush=True)
    previous=[(v[0],s) for v in original for s in v[4].split(' / ')]
    previous.extend((p.name,(p/'task.md').read_text(encoding='utf8').splitlines()[0]) for p in (ROOT/'coding-tasks-v2').glob('python-*'))
    previous.extend((p['name'],p['requirement'][0]) for p in read(ROOT/'experiments/coding-memory-stage9-2027-01-01/holdout.json'))
    refs=refs_of()
    specs,rows,review=[],[],[]
    inputs=pool()
    def fingerprint(pair):
        values=[json.loads(ref(pair,x)) for x in inputs]
        return sha(json.dumps(values,ensure_ascii=False,sort_keys=True))
    trainrefs=check_source()
    assert all(fingerprint(trainrefs[m['key']])==m['behaviour'] for m in read(TRAIN/'manifest.json'))
    extra=[]
    for i,(k,pair) in enumerate(refs.items()):
        rid='T%04d'%i
        text=pair[0]
        h=fingerprint(pair)
        duplicate=h in blocked or norm(text) in {norm(s) for _,s in previous}
        blocked.add(h)
        near=sorted([(overlap(grams(text),grams(s)),pid) for pid,s in previous],reverse=True)
        review.append([rid,near[0][1],round(near[0][0],4),duplicate])
        previous.append((rid,text))
        rng=random.Random(14300+i)
        cases=[]
        for j,n in enumerate([4,6,5,1,2,1,2,3,3,4,4,5,5,6,7,7,8,9]):
            while True:
                x=[rng.randint(-6,6) for _ in range(n)]
                if j in (2,9,14):x[1]=x[0]
                if j in (6,10,12):x[-1]=0
                if j==15:x=[x[0]]*n
                if str(x) not in [v[2] for v in cases]:break
            cases.append(['reserve-%d'%j,'public' if j<3 else 'holdout',str(x),ref(pair,x)])
        if len({v[3] for v in cases})<2:
            x=next(x for x in inputs if ref(pair,x)!=cases[0][3])
            cases[-1][2:]=[str(x),ref(pair,x)]
        kind={int:'int',bool:'bool',list:'list'}[type(pair[1]([1]))]
        name='unit-'+rid.lower()+'-1'
        spec=dict(name=name,javaMethod='solve'+rid,pythonFunction='solve_'+rid.lower(),
                  requirement=[text+'.']+read(TRAIN/'specs.json')[0]['requirement'][1:],returns=kind,cases=cases)
        assert len({v[3] for v in cases})>=2,rid
        specs.append(spec)
        rows.append(dict(id=rid,part='train',key=k,task=name,kind=kind,behaviour=h,rule=text))
        ui.checked(rid,'기준 계산 · 235개 입력 · 기존 동작 해시 및 문장 대조')
    write(source/'manifest.json',rows)
    write(source/'specs.json',specs)
    write(out/'review.json',review)
    print('registry flags', [v for v in review if v[2]>=.245 or v[3]], flush=True)
    args=[sys.executable,'-X','utf8','-B',str(ROOT/'scripts/coding/make-tasks.py'),'--specs',str(source/'specs.json'),'--out',str(source/'tasks')]
    for extra in ([],['--check']):subprocess.run(args+extra,check=True,stdout=subprocess.DEVNULL)
    write(source/'sha256.json',{p.relative_to(source).as_posix():sha(p) for p in source.rglob('*') if p.is_file()})
    (out/'guides.txt').write_text('\n'.join(v[1] for v in reserves.R)+'\n',encoding='utf8')
    ui.checked('과제 생성 및 검증','학습 전용 예비 문제 · 두 언어')
    prepare(out,source,refs,ui)

if __name__=='__main__':
    out=LAB/sys.argv[1]
    out.mkdir()
    with live_job('14단계 · 예비 문제 검증','분할 목록 대조 · 독립 계산 · 두 언어 검사',2*len(reserves.R)+4,out/'live.json') as ui:
        registry(out)
