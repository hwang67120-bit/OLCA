"""Read existing first-answer evidence under LIVE. Never evaluate generated code."""
import argparse
import hashlib
import inspect
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_job import live_job


def remote_read():
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()


    path = Path('experiments/reason13/first1')
    for line in (path/'runs.jsonl').read_text().splitlines():
        r = json.loads(line)
        if r["firstOutcome"] == "PASSED":
            continue
        task = r['taskId']
        lang = task.split('-')[0]
        a = path/'coding-runs'/r['runId']/'attempt-1'
        folder = Path('../input/dev/tasks')/task
        item = {k:r[k] for k in ('runId','taskId','firstOutcome','firstPublicFailed','firstHoldoutFailed','attempts')}
        item.update(prompt=digest(a/'prompt.txt'), responses=digest(a/'raw-response.txt'),
                    taskHash=digest(folder/'task.md'), caseHash=digest(folder/'cases.tsv'))
        j = a/'judge'/'judge-result.json'
        details = (r.get("detail") or "").splitlines()
        if j.exists():
            cases = json.loads(j.read_text())["cases"]
            table = (folder/'cases.tsv').read_text().splitlines()
            assert len(cases)==len(table) and all(
                [c['name'],c['visibility'],c['input'],c['expected']]==line.split('\t') for c,line in zip(cases,table))
            failed = [c for c in cases if not c['passed']]
            assert len(failed) == r['firstPublicFailed'] + r['firstHoldoutFailed']
            assert sum(c['visibility']=='public' for c in failed)==r['firstPublicFailed']
            assert all(c['passed']==(not c['error'] and not c['inputMutated'] and c['actual']==c['expected']) for c in cases)
            item['mutationOnly']=sum(not c['error'] and c['inputMutated'] and c['actual']==c['expected'] for c in failed)
            item['wrongValue']=sum(not c['error'] and c['actual']!=c['expected'] for c in failed)
            item['errorTypes']=dict(Counter(re.split(r'[:\s]',c['error'])[0].split('.')[-1] for c in failed if c['error']))
            body=(a/'body.txt').read_text()
            item['hasReturn']=bool(re.search(r'\breturn\b',body))
            if task.startswith('java-unit-r2001-'):
                item['numericTypes']=re.findall(r'\b(int|long|float|double)\s+\w+\s*=',body)
                item['distances']={}
                for how in ('near','far'):
                    for precision in ('exact','integer','float'):
                        hits=0
                        for c in cases:
                            xs=list(map(int,re.findall(r'-?\d+',c['input'])))
                            if not xs or c['error']:continue
                            n=len(xs)
                            center=sum(xs)/n
                            if precision=='integer':center=int(center)
                            d=[abs(x*n-sum(xs)) if precision=='exact' else abs(x-center) for x in xs]
                            which=d.index((min if how=='near' else max)(d))
                            hits+=str(which)==c['actual']
                        item['distances'][how+'-'+precision]=hits
            def nums(v):
                return list(map(int,re.findall(r'-?\d+',str(v))))
            flags = Counter()
            for c in failed:
                xs=nums(c['input'])
                if c['error']: flags['exception']+=1
                if c['inputMutated']: flags['mutated']+=1
                if len(xs)==1: flags['single']+=1
                if len(xs)%2==0: flags['even']+=1
                if len(set(xs)) < len(xs): flags['dup']+=1
                if any(n<0 for n in xs): flags['negative']+=1
                if 0 in xs: flags['zero']+=1
                if len(nums(c['expected']))>len(nums(c['actual'])):flags['short']+=1
                if len(nums(c['expected']))<len(nums(c['actual'])):flags['long']+=1
            item.update(failed=len(failed),total=len(cases),flags=dict(flags),judgeHash=digest(j))
        else:
            reason=details[0] if details else ''
            item['reason']=next((x for x in ('본문 구간 밖','고정된 함수','코드 블록이 닫히지','코드 블록이 비어','코드 블록이 0','코드 블록이 2','코드 블록이 3','함수 본문이 비어','경계 표시','응답이 비어','고정된 메서드') if x in reason),'other')
            if (a/'judge/run/policy.log').exists():
                item['reason']='policy'
                item['ops']=re.findall(r'Unsupported answer operation:?\s+([a-zA-Z0-9_./#$:]+)', (a/'judge/run/policy.log').read_text())
            raw = (a/'raw-response.txt').read_text()
            item['markers']=[raw.count('OLCA_BODY_BEGIN'),raw.count('OLCA_BODY_END')]
            item['wrapping'] = dict(fences=raw.count(chr(96)*3),defs=len(re.findall(r'\bdef\s+',raw)),
                imports=len(re.findall(r'\bimport\s+',raw)),classes=len(re.findall(r'\bclass\s+',raw)))
        print(json.dumps(item),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--repo',required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    root=Path('experiments/reasoning-v1')
    args.out.mkdir(exist_ok=False)
    with live_job('13단계 · Qwen 3B 실패 원인 대조','기존 첫 답 · 요구사항과 판정 근거 · 신규 생성 없음',50,args.out/'live.json') as ui:
        ui.phase('첫 측정과 반복 기록의 해시 및 개발 자료 대조')
        meta=json.loads((root/'diagnostic-01/metadata.json').read_text(encoding='utf8'))
        old={r['taskId']:r for r in meta['first1']['rows'] if r['firstOutcome']!='PASSED'}
        repeat={r['taskId']:r for r in meta['first2']['rows']}
        source=root/'draft-03/dev'
        sha=(source/'sha256.json').read_bytes()
        assert hashlib.sha256(sha).hexdigest()=='08ccaf20f3316f6c1d02d876cd1f5b82cdf523b7e6cfba87ffd49072ff2970c3'
        hashes=json.loads(sha)
        assert len(old)==50 and len(repeat)==60
        rows={}
        cmd=['ssh','-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-i',
             str(Path.home()/'.ssh/id_ed25519_olca'),'mycom@192.168.0.109',
             'cd '+shlex.quote(args.repo)+' && /usr/bin/python3.12 -B -u -']
        sourcecode='import hashlib,json,re\nfrom pathlib import Path\nfrom collections import Counter\n'+inspect.getsource(remote_read)+'\nremote_read()\n'
        with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8') as proc:
            proc.stdin.write(sourcecode)
            proc.stdin.close()
            for line in proc.stdout:
                row=json.loads(line)
                task=row['taskId']
                ref=old[task]
                assert task not in rows and row['attempts']==1
                assert all(row[k]==ref[k] for k in ('runId','prompt','responses','firstOutcome','firstPublicFailed','firstHoldoutFailed'))
                assert all(row[k]==repeat[task][k] for k in ('prompt','responses','firstOutcome'))
                for k,file in [('caseHash','cases.tsv'),('taskHash','task.md')]:
                    assert row[k]==hashes['tasks/'+task+'/'+file]
                assert ('failed' in row)==(ref['firstOutcome']=='TESTS_FAILED')
                row['finish']=ref['finish']
                rows[task]=row
                msg=row['firstOutcome']+' · '+('공개 실패 %s · 비공개 실패 %s'%(row['firstPublicFailed'],row['firstHoldoutFailed']) if 'failed' in row else '판정 단계 확인')+' · 해시 일치'
                ui.checked(task,msg)
            assert proc.wait()==0 and set(rows)==set(old)
        (args.out/'evidence.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf8')


if __name__=='__main__':
    main()
