"""Check persisted auxiliary targets without invoking the pair generator."""
from pathlib import Path
import sys,ast,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from reserve import refs_of,reserves
from olca_ml.training.train_lora import read_examples
from collections import Counter

def main(data,extra,out,ui):
    base=read(TRAIN/'manifest.json')+read(extra/'source/manifest.json')
    specs={m['id']:m for m in base}
    funcs={**check_source(),**refs_of()}
    detail=(LAB/'meanings.txt').read_text(encoding='utf8').splitlines()
    labels={'R%04d'%int(x.split()[0]):x.split(' ',1)[1] for x in detail}
    labels.update({'T%04d'%i:r[2] for i,r in enumerate(reserves.R)})
    assert len(set(labels.values()))==len(labels)
    used=set()
    for folder in (LAB/'orig01',extra):
        for f in (folder/'judge/tasks').glob('java-*/cases.tsv'):
            for line in f.read_text(encoding='utf8').splitlines():
                used.add(tuple(ast.literal_eval(line.split('\t')[2])))
    matrix=read(data/'audit.json')
    a,b,c=[read_examples(data/k) for k in 'ABC']
    assert len(matrix)==len(a)==200 and len(b)==len(c)==400
    assert a==b[::2]==c[::2]
    counts=Counter()
    for proof,u,v in zip(matrix,b[1::2],c[1::2]):
        tid=proof['id']
        rid=tid.split('-')[2].upper()
        group=proof['group']
        assert u['taskId']==v['taskId']==tid+'-aux' and u['body']==v['body']
        assert sha(u['body'])==proof['target']
        fields=dict(l.split(' = ',1) for l in u['body'].splitlines())
        copied=dict(l.split(' 항목은 ',1) for l in v['user'].splitlines()[2:])
        assert fields==copied and u['body'] not in u['user']
        x=ast.literal_eval(re.search(r'입력 (\[[^\]]+\])',u['user']).group(1))
        assert x==proof['inputs'][0]
        for item in proof['inputs']:
            assert 5<=len(item)<=9 and min(item)>=-6 and max(item)<=6 and tuple(item) not in used
            used.add(tuple(item))
        f=funcs[specs[rid]['key']][2]
        z=f(x[:])
        if group in ['H1','H2']:
            options=proof['options']
            assert u['user'].splitlines()[-2:]==[str(i)+'. '+labels[k] for i,k in enumerate(options,1)]
            selected=[k for k in options if funcs[specs[k]['key']][2](x[:])==z]
            assert selected==[rid] and options[int(fields['번호'])-1]==rid
            assert fields['선택']==labels[rid] and json.loads(fields['결과'])==z
            counts[group+'-'+fields['번호']]+=1
        elif group=='H3':
            index,n=map(int,re.search(r'위치 (\d+)의 값만 (-?\d+)',u['user']).groups())
            y=x[:]
            y[index]=n
            assert y==proof['inputs'][1] and z!=f(y)
            assert json.loads(fields['변경 전'])==z and json.loads(fields['변경 후'])==f(y)
        else:
            assert group=='H4' and json.loads(fields['중간 상태'])==z
            if isinstance(z,list):
                total=sum(sum(z[i:]) for i in range(len(z)))
            else:
                total=sum(max(it,z)-min(it,z) for it in x)
            assert total==int(fields['최종값'])
        counts[group]+=1
        ui.checked(tid,group+' · 저장된 질문에서 입력 복원 · 기준 계산과 대조 · 명시 정보 일치')
    write(out/'summary.json',dict(counts))
    print(dict(counts),flush=True)
if __name__=='__main__':
    out=LAB/sys.argv[3]
    out.mkdir()
    with live_job('14단계 · 보조 정답 재검수','학생에게 전달될 문항과 정답을 다시 읽어 대조',200,out/'live.json') as ui:
        main(LAB/sys.argv[1],LAB/sys.argv[2],out,ui)
