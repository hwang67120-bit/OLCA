"""Separate revision for the ten previously unpaired primitive tasks. Never writes in the baseline."""
import sys,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from prepare import prepare

OLD=LAB/'data02'
REPAIR=LAB/'repair01'
KEYS=['R%04d'%i for i in [8,13,14,18,19,20,21,24,25,26]]
def baseline():
    assert sha(OLD/'sha256.json')=='ff5bd6a091ac22a7a0e264b35bdea8fa78408003481dfa9ff62c6a52490b32b4'
    assert all(sha(OLD/f)==h for f,h in read(OLD/'sha256.json').items())
    assert read(LAB/'gate02/gate.json')['required']==KEYS
    assert read(LAB/'review01/review.json')['missingDirect']==KEYS
    return read(OLD/'slots.json')

def subset(out,ui):
    old=baseline()
    refs=check_source()
    prior=LAB/'orig01'
    assert sha(prior/'teacher/index.json')==read(OLD/'summary.json')['trials']['teacher']['index']
    index=read(prior/'teacher/index.json')
    ui.checked('기준 자료','data02 · 원형 자료 해시 · 누락 목록 일치')
    s=out/'source'
    s.mkdir()
    rows=[m for m in read(TRAIN/'manifest.json') if m['id'] in KEYS]
    assert [m['id'] for m in rows]==KEYS
    guides=(LAB/'guides.txt').read_text(encoding='utf8').splitlines()
    chosen={}
    for r in rows:
        n=int(r['id'][1:])
        assert r['part']=='train' and r['kind']=='list' and old[str(n)].startswith('T')
        chosen[r['id']]=n
        verdict={}
        for lang in ('java','python'):
            tid=lang+'-'+r['task']
            shutil.copytree(TRAIN/'tasks'/tid,s/'tasks'/tid)
            verdict[lang]=[v['decision'] for v in index if v['task']==tid]
            assert verdict[lang][-1]=='ACCEPT' or len(verdict[lang])==3
        assert sum('ACCEPT' in v for v in verdict.values())==1
        print(r['id'],old[str(n)],verdict,flush=True)
        ui.checked(r['id'],'기존 1개 언어 보류 · 양쪽 신규 요청 대상')
    write(s/'manifest.json',rows)
    write(s/'sha256.json',{f.relative_to(s).as_posix():sha(f) for f in s.rglob('*') if f.is_file()})
    write(out/'set1.json',dict(chosen=chosen))
    (out/'guides.txt').write_text('\n'.join(guides[i] for i in chosen.values())+'\n',encoding='utf8')
    prepare(out,s,refs,ui)
    assert read(out/'ready.json')['info']==read(prior/'ready.json')['info']
    original=read(prior/'judge/hashes.json')
    hashes=read(out/'judge/hashes.json')
    assert all(original[f]==h for f,h in hashes.items())
    print('matching files',len(hashes),flush=True)
    ui.checked('원형 판정기 일치','기존 판정 파일, 과제, 50개 사례가 동일함')
if __name__=='__main__':
    REPAIR.mkdir()
    with live_job('14단계 보완 · 원본 보존 및 판정 준비','기본 연산 10개 · 새 학습 전용 사본 · 두 기준 계산',25,REPAIR/'live.json') as ui:
        subset(REPAIR,ui)
