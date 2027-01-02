"""Paired target synthesis on fresh inputs from the training split only."""
from shared import *
import ast

REQ={31,32,33,34,36,39,40,43,45,47,49,54,56,58,61,62,67,69,72,76}
EDGE={35,38,41,51,52,55,60,70,73,74,78,79,81,83,84,85,89,90,91,97}
def axis(slot):
    return 'H4' if slot<30 else 'H1' if slot in REQ else 'H3' if slot in EDGE else 'H2'

def auxiliary(tid,slot,rows,pairs,description,used):
    lang,problem=tid.split('-',1)
    rid=problem.split('-')[1].upper()
    row=rows[rid]
    pair=pairs[rid]
    group=axis(slot)
    rng=random.Random('olca-14-pair-'+tid)
    distractors=sorted(k for k,r in rows.items() if r['kind']==row['kind'] and k!=rid)
    rng.shuffle(distractors)
    label=lang+' 과제. 위치는 0부터 센다. '+row['rule']+'\n'
    choices=[]
    for _ in range(5000):
        x=[rng.randint(-6,6) for i in range(rng.randint(5,9))]
        if tuple(x) in used:continue
        a=ref(pair,x)
        inputs=[x]
        if group in ['H1','H2']:
            other=next((k for k in distractors if ref(pairs[k],x)!=a),None)
            if other is None:continue
            choices=[rid,other]
            rng.shuffle(choices)
            p=1+choices.index(rid)
            assert [i+1 for i,k in enumerate(choices) if ref(pairs[k],x)==a]==[p]
            labels=[description[k] for k in choices]
            assert len(set(labels))==2
            kind='반환 대상' if group=='H1' else '계산 절차'
            bq=f'요구사항에 맞는 {kind} 하나를 고르고 이 입력의 결과를 계산한다.\n입력 {x}\n1. {labels[0]}\n2. {labels[1]}'
            fields={'번호':str(p),'선택':labels[p-1],'결과':a}
        elif group=='H3':
            j=rng.randrange(len(x))
            y=x[:]
            y[j]=rng.choice([-1,0,1,-6,6,x[(j+1)%len(x)]])
            if tuple(y) in used or x==y:continue
            b=ref(pair,y)
            if a==b:continue
            assert sum(i!=j for i,j in zip(x,y))==1
            inputs.append(y)
            bq=f'입력 {x}에서 위치 {j}의 값만 {y[j]}로 바꾼다. 변경 전과 후의 반환값을 차례로 계산한다.'
            fields={'변경 전':a,'변경 후':b}
        else:
            state=json.loads(a)
            if type(state)==list:
                if len(state)<2:continue
                z=sum((j+1)*v for j,v in enumerate(state))
                assert z==sum(sum(state[i:]) for i in range(len(state)))
                action='반환 목록의 각 항에 1부터 시작하는 순번을 곱해 모두 더한다.'
            else:
                assert type(state)==int
                z=sum(abs(t-state) for t in x)
                assert z==sum(max(t,state)-min(t,state) for t in x)
                action='원래 입력의 각 항과 반환값 간 차이의 절댓값을 모두 더한다.'
            bq=f'입력 {x}의 반환값을 중간 상태로 구한다. 이어서 '+action
            fields={'중간 상태':a,'최종값':str(z)}
        break
    else:raise ValueError('no fresh input for '+tid)
    for v in inputs:
        assert tuple(v) not in used
        used.add(tuple(v))
    body='\n'.join(f'{k} = {v}' for k,v in fields.items())
    cq='이미 정해진 기록의 각 값을 옮긴다. 계산은 필요 없다.\n'+'\n'.join(f'{k} 항목은 {v}' for k,v in reversed(list(fields.items())))
    system='text 코드 블록 하나에 한 줄씩 항목명 = 값 형식으로 쓴다. 다른 설명은 쓰지 않는다. 항목 순서 '+', '.join(fields)
    meta=dict(taskId=tid+'-aux',problem=problem,language='text',system=system,body=body,bodySha256=sha(body),
              fold=1,axis=group,sourceLanguage=lang,model='paired-reference-v1',sourceRun=tid)
    result=[dict(meta,user=label+q) for q in [bq,cq]]
    trace=dict(id=tid,slot=slot,group=group,inputs=inputs,options=choices,key=row['key'],target=sha(body),
               rule=sha(row['rule']),inputHashes=[sha(str(x)) for x in inputs],source='training-only synthetic')
    return result,trace
