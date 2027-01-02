"""Live teacher generation. No student training or access to evaluation tasks."""
import sys, time, base64, re, concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from olca_ml.training.train_lora import encode
from olca_ml.data.build_dataset import split_prompt

OPTIONS=[(1401,0.0),(1402,0.35),(1403,0.65)]
def prompt(row,lang,hint,k):
    kind=row['kind']
    if lang=='java':
        decl={'int':'int','bool':'boolean','list':'List<Integer>'}[kind]
        rule=f"""Write the body for a Java method that returns {decl} and has parameter List<Integer> input. java.util.* is already imported. Use input.size() and input.get(i). Use only simple loops, List, ArrayList, HashMap, HashSet, Collections.sort, Math.abs/min/max. No streams, Collections.swap, Arrays, Optional, utility methods or nested functions. Never modify input. Compare numeric values, not object identities."""
    else:
        decl={'int':'int','bool':'bool','list':'list[int]'}[kind]
        rule=f"""Write the body of a Python function that returns {decl} and has parameter values: list[int]. Use the name values. Never mutate values. Use only builtin loops, arithmetic, lists, dicts, sets and builtin functions. No imports. No function declaration."""
    user=rule+'\nTask: '+row['rule']+'\nImplementation guidance: '+hint+'\nThe array is never null. Length 1 to 9. Values from -6 to 6. Handle singleton inputs. Indices start at zero. Return the result.'
    if k==1:user+='\nDouble-check boundary cases and use straightforward loops with a separate result variable.'
    if k==2:user+='\nPrefer explicit exhaustive iteration over clever shortcuts. Review duplicates, negative values, zero, and off-by-one errors.'
    user+='\nOnly the function body inside a single '+lang+' fenced block. You MUST explicitly use the return keyword to return the result from the function. A standalone expression is invalid. No explanation, no outer declaration, no examples or tests.'
    return [dict(role='system',content='You are a precise code generator. Output only the requested function body.'),dict(role='user',content=user)]

def generate(ui,tid,row,hint,k,seq,output):
    msg=prompt(row,tid.split('-')[0],hint,k)
    seed,temp=OPTIONS[k]
    job=dict(model=MODEL,messages=msg,stream=True,options=dict(seed=seed,temperature=temp,num_predict=1024))
    payload=json.dumps(job,ensure_ascii=False).encode()
    write(output/'request.json',job)
    ui.phase(tid+' · 교사 생성 요청 '+str(k+1))
    parts=[]
    painted=False
    last=0
    finished=False
    with urllib.request.urlopen(urllib.request.Request(URL+'chat',data=payload,headers={'Content-Type':'application/json'}),timeout=210) as response:
        for line in response:
            chunk=json.loads(line)
            if 'error' in chunk:raise RuntimeError('Ollama error')
            part=chunk['message']['content']
            if part:parts.append(part)
            finished=chunk.get('done',False)
            if parts and (not painted or time.monotonic()-last>.065 or finished):
                paint=ui.panel(tid+' · 7B · 시도 '+str(k+1),str(seq)+'번째 요청',''.join(parts),'teacher-'+str(seq),not painted)
                if not painted:
                    painted=paint
                    if not painted:print('DISPLAY MISSING',seq,tid,flush=True)
                    elif seq==1 or seq%10==0:print('LIVE STREAM painted',seq,tid,flush=True)
                last=time.monotonic()
    if not finished or not parts:raise RuntimeError('incomplete generation')
    raw=''.join(parts)
    (output/'response.txt').write_bytes(raw.encode())
    info=dict(requestHash=sha(payload),responseHash=sha(raw),seed=seed,temperature=temp,painted=painted,
              chunks=len(parts),finish=chunk.get('done_reason'),tokens=chunk.get('eval_count'),seq=seq)
    write(output/'stream.json',info)
    if not painted:raise RuntimeError('no paint ack')
    return raw,info

def launch(work,channel):
    cmd=ENV+'umask 077; '+"""cp=$(sed -n 's/^CODING_CLASSPATH=//p' ../classpath.txt); test -n "$cp"; """+f'exec java -cp "{work}:$cp" TeacherJudge {work} {channel}'
    proc=subprocess.Popen(SSH+[cmd],stdin=subprocess.PIPE,stdout=subprocess.PIPE,encoding='utf8',errors='strict')
    if proc.stdout.readline().strip()!='READY':
        raise RuntimeError('no judge connection')
    return proc

def judge(proc,tid,raw):
    proc.stdin.write(tid+' '+base64.b64encode(raw.encode()).decode()+'\n')
    proc.stdin.flush()
    line=proc.stdout.readline()
    if not line:raise RuntimeError('judge disconnected')
    record=json.loads(line)
    assert record['task']==tid
    return record

def screen(item,tokenizer,info,output):
    if item['status']=='ENV_UNVERIFIABLE':raise RuntimeError('judge unavailable '+item['run'])
    body=item.pop('body',None)
    student=item.pop('prompt',None)
    if not body:return item['outcome']
    assert item['status']=='PASS_FIRST_TRY' and item['image']==IMAGE
    assert item['public']==item['private']==0
    system,user=split_prompt(student)
    tid=item['task']
    lang,problem=tid.split('-',1)
    var='input' if lang=='java' else 'values'
    item['referencesInput']=bool(re.search(r'\b'+var+r'\b',body))
    item['literalTable']=bool(re.search(r'(?:\[\s*|\.of\(\s*|\{\s*)-?\d+(?:\s*,\s*-?\d+){2,}',body))
    if item['hardcode'] or not item['referencesInput'] or item['literalTable']:return 'INPUT_SCREEN'
    if info['finish']!='stop':return 'OUTPUT_LIMIT'
    ex=dict(taskId=tid,problem=problem,language=lang,system=system,user=user,body=body,bodySha256=sha(body),
            fold=1,sourceRun=item['run'],model=MODEL,sourceHash=info['responseHash'])
    enc=encode(tokenizer,ex,1024)
    if not enc:return 'TOO_LONG'
    item.update(length=len(enc[0]),targets=sum(x!=-100 for x in enc[1]),bodyHash=sha(body))
    write(output/'example.json',ex)
    return 'ACCEPT'

def main():
    batch=LAB/sys.argv[1]
    subset=sys.argv[3] if len(sys.argv)>3 else ''
    assert not subset or re.fullmatch('set[0-9]+',subset)
    out=batch/('teacher'+subset)
    resume=len(sys.argv)>=3 and sys.argv[2].startswith('resume') and sys.argv[2].isalnum()
    out.mkdir(exist_ok=resume)
    log=out/(sys.argv[2]+'.json' if resume else 'live.json')
    assert not log.exists() and not (out/'index.json').exists()
    src=TRAIN if sys.argv[1].startswith('orig') else batch/'source'
    rows=read(src/'manifest.json')
    assert all(r['part']=='train' for r in rows)
    hints=(LAB/'guides.txt' if src==TRAIN else batch/'guides.txt').read_text(encoding='utf8').splitlines()
    assert len(hints)==len(rows)
    jobs={lang+'-'+r['task']:(r,h) for r,h in zip(rows,hints) for lang in ['java','python']}
    if src!=TRAIN:
        assert subset
        chosen=read(batch/(subset+'.json'))['chosen']
        jobs={tid:v for tid,v in jobs.items() if v[0]['id'] in chosen}
        assert len(jobs)==2*len(chosen)>0
    with isolated_view('14단계 · Qwen 7B 교사 답안', '실제 생성 · 판정 50사례 · 진행률은 채택 또는 3회 소진 과제',len(jobs),log) as ui:
        info=read(batch/'ready.json')
        assert api()==info['info'] and info['image']==IMAGE
        work=info['work']
        assert re.fullmatch(r'\.\./stage14-[a-zA-Z0-9]+',work)
        ui.phase('학생 토크나이저 · 판정기 연결')
        from transformers import AutoTokenizer
        tokenizer=AutoTokenizer.from_pretrained(str(CACHE),local_files_only=True)
        assert sha(CACHE/'tokenizer.json')=='c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539'
        procs=[]
        recs=[]
        accepted=set()
        seq=max((read(p)['seq'] for p in out.glob('*/stream.json')),default=0)
        try:
            for channel in range(2):procs.append(launch(work,channel))
            print('judges ready',len(jobs),flush=True)
            with cf.ThreadPoolExecutor(max_workers=2) as pool:
                for k in range(3):
                    pending={}
                    def collect():
                        for f in cf.wait(pending,return_when=cf.FIRST_COMPLETED).done:
                            channel,tid,folder,gen=pending.pop(f)
                            item=f.result()
                            decision=screen(item,tokenizer,gen,folder)
                            item.update(decision=decision,attempt=k+1,**gen)
                            write(folder/'result.json',item)
                            recs.append(item)
                            if decision=='ACCEPT':accepted.add(tid)
                            if decision=='ACCEPT' or k==2:
                                ui.checked(tid,f'{k+1}회 · '+('50사례 통과 · 채택 후보' if decision=='ACCEPT' else '3회 소진 · 보류')+f' · 후보 {len(accepted)}개',True)
                            if len(recs)%10==0 or len(recs)==1 or k==2:
                                print('judged',len(recs),'accepted',len(accepted),'last',tid,decision,flush=True)
                    for tid,(row,hint) in jobs.items():
                        if tid in accepted:continue
                        folder=out/(tid+'-'+str(k+1))
                        if resume and folder.exists():
                            gen=read(folder/'stream.json')
                            raw=(folder/'response.txt').read_bytes().decode()
                            assert sha(raw)==gen['responseHash'] and gen['painted']
                            if (folder/'result.json').is_file():
                                item=read(folder/'result.json')
                                recs.append(item)
                                if item['decision']=='ACCEPT':
                                    accepted.add(tid)
                                if item['decision']=='ACCEPT' or k==2:
                                    ui.checked(tid,'저장된 판정 기록과 응답 해시 대조 · '+item['decision'],True)
                                continue
                            ui.phase(tid+' · 기존 응답 판정 · 생성 없음')
                        else:
                            seq+=1
                            folder.mkdir()
                            raw,gen=generate(ui,tid,row,hint,k,seq,folder)
                        if len(pending)==2:collect()
                        channel=next(i for i in range(2) if i not in {v[0] for v in pending.values()})
                        pending[pool.submit(judge,procs[channel],tid,raw)]=(channel,tid,folder,gen)
                    while pending:collect()
                    print('round',k+1,'accepted',len(accepted),'outstanding',sorted(set(jobs)-accepted),flush=True)
                    assert api()==info['info']
                    if len(accepted)==len(jobs):break
            write(out/'index.json',sorted(recs,key=lambda r:r['seq']))
        finally:
            for p in procs:
                p.stdin.close()
                p.wait(timeout=30)

if __name__=='__main__':
    main()
