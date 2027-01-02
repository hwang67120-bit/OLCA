"""Verify teacher provenance, paired data, and the student's actual input/label masks. No optimizer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from paired import auxiliary,axis
from reserve import refs_of,reserves
from choose import allocation
from collections import Counter,defaultdict
from olca_ml.training.train_lora import read_examples,training_examples,encode,messages_of,target_text
import ast,statistics

def audit_calls(folder,accepted,expected):
    log=folder/('resume1.json' if folder.name=='teacher' else 'live.json')
    live=read(log)
    assert live['ok'] and live['disconnects']==0 and not live['missingDisplay']
    data=read(folder/'index.json')
    assert len(data)==len(list(folder.glob('*/stream.json')))==len(list(folder.glob('*/request.json')))==len(list(folder.glob('*/result.json')))
    counts=Counter()
    for seq,r in enumerate(data,1):
        t=r['task']
        assert t not in accepted
        counts[t]+=1
        assert r['seq']==seq and r['painted'] and r['chunks']>0
        k=r['attempt']
        assert k==counts[t] and 1<=k<=3
        d=folder/(t+'-'+str(k))
        assert read(d/'result.json')==r
        assert all(v==r[key] for key,v in read(d/'stream.json').items())
        assert sha(d/'response.txt')==r['responseHash']
        job=read(d/'request.json')
        assert sha(json.dumps(job,ensure_ascii=False))==r['requestHash']
        assert job['model']==MODEL and job['stream'] and len(job['messages'])==2
        assert job['options']==dict(seed=1400+k,temperature=[0,.35,.65][k-1],num_predict=1024)
        assert r['status'] not in ('RUN_ERROR','ENV_UNVERIFIABLE')
        if r['decision']=='ACCEPT':
            assert r['status']=='PASS_FIRST_TRY' and r['image']==IMAGE
            assert r['private']==r['public']==0 and not r['hardcode'] and r['referencesInput'] and not r['literalTable']
            assert r['finish']=='stop'
            ex=read(d/'example.json')
            assert ex['taskId']==t and ex['sourceRun']==r['run'] and ex['sourceHash']==r['responseHash']
            assert sha(ex['body'])==r['bodyHash']==ex['bodySha256']
            assert 'Implementation guidance:' not in ex['user'] and 'Method: ' not in ex['user']
            accepted[t]=(ex,r)
        else: assert not (d/'example.json').exists()
    assert set(counts)==expected and all(t in accepted or n==3 for t,n in counts.items())
    return dict(calls=len(data),tasks=len(counts),byRound=[dict(Counter(r['decision'] for r in data if r['attempt']==k)) for k in (1,2,3)],
                accepted=sum(t in accepted for t in counts),index=sha(folder/'index.json'))

def lengths(tok,ex):
    inp,labels=encode(tok,ex,1024)
    p=tok.apply_chat_template(messages_of(ex),add_generation_prompt=True,tokenize=False)
    prompt=tok(p,add_special_tokens=False)['input_ids']
    target=tok(target_text(ex),add_special_tokens=False)['input_ids']+[tok.eos_token_id]
    assert inp==prompt+target and labels==[-100]*len(prompt)+target and 1<len(target)<len(inp)<=1024
    return dict(total=len(inp),targets=len(target),input=len(prompt),promptHash=sha(p),targetHash=sha(target_text(ex)),id=ex['taskId'])
def dist(rows):
    vals=sorted(v['total'] for v in rows)
    return dict(n=len(rows),min=vals[0],median=statistics.median(vals),p95=vals[(95*len(vals)-1)//100],max=vals[-1],targets=sum(v['targets'] for v in rows))

def main(extra,out,ui,repair=None,preserve=False):
    original=LAB/'orig01'
    specs={}
    pairs={}
    used=set()
    mapping={}
    original_refs=check_source()
    descriptions=(LAB/'meanings.txt').read_text(encoding='utf8').splitlines()
    for d,s,checks in [(original,TRAIN,original_refs),(extra,extra/'source',refs_of())]:
        ready=read(d/'ready.json')
        assert ready['image']==IMAGE and ready['info']['digest']==MODEL_SHA
        assert sha(d/'judge/hashes.json')==ready['files']
        for f,h in read(d/'judge/hashes.json').items():assert sha(d/'judge'/f)==h
        assert all(sha(s/p)==h for p,h in read(s/'sha256.json').items())
        for m in read(s/'manifest.json'):
            rid=m['id']
            assert m['part']=='train' and rid not in specs
            specs[rid]=m
            pairs[rid]=checks[m['key']]
            i=int(rid[1:])
            mapping[rid]=descriptions[i].split(' ',1)[1] if d==original else reserves.R[i][2]
            assert pairs[rid][0]==m['rule']
            a,b=[(d/'judge/tasks'/(l+'-'+m['task'])/'cases.tsv').read_text(encoding='utf8').splitlines() for l in ['java','python']]
            assert a==b and len(a)==50
            seen=set()
            for line in a:
                _,_,x,y=line.split('\t')
                x=ast.literal_eval(x)
                assert y==ref(pairs[rid],x)
                seen.add(tuple(x))
            assert len(seen)==50
            used.update(seen)
        ui.checked(d.name,'검사 대상 SHA-256 · 두 기준 계산 및 판정 입력 대조',True)
    accepted={}
    trials={}
    checked=set()
    for fold in [original/'teacher',*sorted(extra.glob('teacherset*'))]:
        group=[m['id'] for m in read(TRAIN/'manifest.json')] if fold.parent==original else read(extra/(fold.name[7:]+'.json'))['chosen']
        expected={lang+'-'+specs[k]['task'] for k in group for lang in ['java','python']}
        assert not checked.intersection(expected)
        checked.update(expected)
        trials[fold.name]=audit_calls(fold,accepted,expected)
    ui.checked('교사 응답 추적','원문 해시 · 최대 세 번 · 최초 통과 · 실제 화면 표시',True)
    filled,tried=allocation(extra)
    if repair is not None:
        from repair_prepare import KEYS,baseline
        assert {str(k):v for k,v in filled.items()}==baseline()
        chosen=read(repair/'set1.json')['chosen']
        assert chosen=={k:int(k[1:]) for k in KEYS}
        new={}
        requested={lang+'-'+specs[rid]['task'] for rid in chosen for lang in ('java','python')}
        trials['repair']=audit_calls(repair/'teacherset1',new,requested)
        challenge=LAB/sys.argv[4]
        assert read(challenge/'live.json')['ok']
        checked_again=read(challenge/'results.json')
        assert len(checked_again)==len(new) and {r['task'] for r in checked_again}==set(new)
        for v in checked_again:
            r=new[v['task']][1]
            assert v['ok'] and v['sourceRun']==r['run'] and v['sourceHash']==r['responseHash']
        for path in (challenge/'judge/tasks').glob('java-*/cases.tsv'):
            for line in path.read_text(encoding='utf8').splitlines():
                used.add(tuple(ast.literal_eval(line.split('\t')[2])))
        assert requested<=checked
        for t in requested:accepted.pop(t,None)
        accepted.update(new)
        swaps={}
        for rid,i in chosen.items():
            if all(lang+'-'+specs[rid]['task'] in new for lang in ('java','python')):
                swaps[rid]=filled[i]
                filled[i]=rid
        write(out/'replacement.json',dict(selected=swaps,missing=sorted(set(chosen)-swaps.keys())))
        print('new pairs',swaps,flush=True)
        ui.checked('보완판','두 언어 새 판정 동시 통과 '+str(len(swaps))+'개 · 기존 원형 응답 재사용 없음',True)
    assert len(filled)==len(set(filled.values()))==100
    rows={k:specs[k] for k in filled.values()}
    assert len({r['behaviour'] for r in rows.values()})==100
    assert not set(rows).intersection(read(extra/'set1.json')['excluded'])
    print('trials',trials,flush=True)
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(CACHE),local_files_only=True)
    assert sha(CACHE/'tokenizer.json')=='c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539'
    ui.checked('학생 토크나이저','고정한 리비전 및 파일 SHA-256 일치',True)
    sets={k:[] for k in 'ABC'}
    sizes={k:[] for k in sets}
    audit=[]
    qualified=set()
    original_inputs=len(used)
    kept={}
    if preserve:
        from repair_prepare import OLD
        prior=read(OLD/'audit.json')
        bb,cc=[read_examples(OLD/k)[1::2] for k in 'BC']
        for proof,b,c in zip(prior,bb,cc,strict=True):
            tid=proof['id']
            if tid.split('-')[2].upper()!=filled[proof['slot']]:continue
            if not set(proof['options'])<=rows.keys():continue
            if any(tuple(x) in used for x in proof['inputs']):continue
            assert accepted[tid][1]['run']==proof['run']
            kept[tid]=((b,c),proof)
            used.update(tuple(x) for x in proof['inputs'])
        print('retained auxiliary pairs',len(kept),flush=True)
    for slot in range(100):
        rid=filled[slot]
        for lang in ('java','python'):
            t=lang+'-'+rows[rid]['task']
            ex,r=accepted[t]
            assert ex['problem']==rows[rid]['task'] and ex['language']==lang
            qualified.add(t)
            (b,c),proof=kept[t] if t in kept else auxiliary(t,slot,rows,pairs,mapping,used)
            assert b['body']==c['body'] and b['user']!=c['user']
            code=lengths(tok,ex)
            assert code['total']==r['length'] and code['targets']==r['targets']
            proof.update(run=r['run'],attempt=r['attempt'],responseHash=r['responseHash'],requestHash=r['requestHash'],bodyHash=r['bodyHash'])
            for k,side in zip('ABC',[None,b,c]):
                sets[k].append(ex)
                sizes[k].append(code)
                if side:
                    sizes[k].append(lengths(tok,side))
                    sets[k].append(side)
            assert sizes['B'][-1]['targetHash']==sizes['C'][-1]['targetHash']
            audit.append(proof)
            ui.checked(t,proof['group']+' · 검증 코드 · 보조 정답 · 입력 중복 · 손실 구간',True)
    counts=Counter(m['group'] for m in audit)
    assert counts=={'H1':40,'H2':60,'H3':40,'H4':60}
    assert sets['A']==sets['B'][::2]==sets['C'][::2]
    assert len({p['bodyHash'] for p in audit})==len(audit)
    stats={k:dist(v) for k,v in sizes.items()}
    assert stats['B']['targets']==stats['C']['targets']
    for k in 'ABC':
        d=out/k
        d.mkdir()
        with (d/'examples.jsonl').open('x',encoding='utf8',newline='\n') as f:
            for r in sets[k]:print(json.dumps(r,ensure_ascii=False),file=f)
        write(d/'tokens.json',sizes[k])
        examples=training_examples(read_examples(d),0)
        assert examples==sets[k] and len({r['taskId'] for r in examples})==len(examples)
        assert [lengths(tok,r) for r in examples]==sizes[k]
        ui.checked('조건 '+k,'학습기 재로딩 · 전체 토큰과 손실 대상 일치',True)
    write(out/'audit.json',audit)
    write(out/'slots.json',dict(sorted(filled.items())))
    write(out/'held.json',dict(heldPassed=sorted(set(accepted)-qualified),failed=sorted(checked-set(accepted))))
    result=dict(trials=trials,stats=stats,groups=dict(counts),newInputs=len(used)-original_inputs,
                original=sum(k.startswith('R') for k in rows),supplement=sum(k.startswith('T') for k in rows),
                unpaired=len(accepted)-len(qualified),rejected=len(checked)-len(accepted),uniqueInputsReserved=original_inputs,
                repeatedTargets={k:len(v)-len({x['targetHash'] for x in v}) for k,v in sizes.items()},
                auxB=dist(sizes['B'][1::2]),auxC=dist(sizes['C'][1::2]))
    write(out/'summary.json',result)
    hashes={p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}
    write(out/'sha256.json',hashes)
    assert all(sha(out/p)==h for p,h in read(out/'sha256.json').items())
    print('metrics',stats,counts,'file hashes',sha(out/'sha256.json'),flush=True)
    ui.checked('자료 저장','파일별 SHA-256 대조 · 학습 미실행',True)
if __name__=='__main__':
    out=LAB/sys.argv[2]
    out.mkdir()
    preserve=len(sys.argv)==6 and sys.argv[-1]=='--preserve'
    repair=LAB/sys.argv[3] if len(sys.argv)>=5 else None
    assert len(sys.argv) in (3,5) or preserve
    with isolated_view('14단계 · 학습 자료 구성 및 대조','공통 코드 200건 · 보조 문항 200쌍 · 학생 토크나이저',208+int(repair is not None),out/'live.json') as ui:
        main(LAB/sys.argv[1],out,ui,repair,preserve)
