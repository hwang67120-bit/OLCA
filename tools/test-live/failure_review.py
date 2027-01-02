"""Cross-check the analyst's annotations against archived development evidence."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from live_job import live_job

ROOT=Path('experiments/reasoning-v1')
GROUPS=['요구사항 이해','알고리즘 선택','조건 처리','구현']
AXES=dict(novel='새 문제',change='조건 변화',compose='규칙 조합',wording='표현 변화')


def main():
    inp=ROOT/'causes-02'
    out=ROOT/sys.argv[1]
    out.mkdir(exist_ok=False)
    read=lambda p:json.loads(p.read_text(encoding='utf8'))
    with live_job('13단계 · 3B 실패 분류 검증','주원인 1개씩 · 첫 답 50건 · 반복 기록 제외',50,out/'live.json') as ui:
        ui.phase('판정 원본·실행 ID·검토표 대조')
        meta=read(ROOT/'diagnostic-01/metadata.json')
        old=read(ROOT/'causes-01/evidence.json')
        rows=read(inp/'evidence.json')
        dev=ROOT/'draft-03/dev'
        assert hashlib.sha256((dev/'manifest.json').read_bytes()).hexdigest()==read(dev/'sha256.json')['manifest.json']
        axes={r['task']:AXES[r['axis']] for r in read(dev/'manifest.json')}
        failed={r['taskId']:r for r in meta['first1']['rows'] if r['firstOutcome']!='PASSED'}
        assert set(old)==set(rows)==set(failed) and len(failed)==50
        assert len({r['runId'] for r in rows.values()})==50
        results=[]
        seen=set()
        for line in (inp/'review.tsv').read_text(encoding='utf8').splitlines():
            task,primary,sub,note=line.split('\t')
            r=rows[task]
            assert task not in seen and primary in GROUPS and note
            seen.add(task)
            for field in ('runId','firstOutcome','firstHoldoutFailed','firstPublicFailed','prompt','responses'):
                assert failed[task][field]==old[task][field]==r[field]
            assert old[task].get('judgeHash')==r.get('judgeHash')
            lang,name=task.split('-',1)
            stage=r['firstOutcome']
            kind='제출·정책'
            if stage=='TESTS_FAILED':
                nerr=sum(r['errorTypes'].values())
                assert r['failed']==r['wrongValue']+nerr+r['mutationOnly']==r['firstPublicFailed']+r['firstHoldoutFailed']
                assert r['total']==18
                if r['mutationOnly']==r['failed']:
                    assert sub=='입력 변경' and primary=='구현'
                    kind='입력 변경만'
                elif nerr==r['failed']:
                    kind='예외만'
                elif nerr or r['mutationOnly']:
                    kind='복합'
                else:
                    kind='반환값만'
                if sub=='반환 누락':
                    assert not r['hasReturn'] and nerr==18 and r['errorTypes']=={'ValueError':18}
                if sub=='수치 정밀도':
                    assert set(r['numericTypes'])=={'int'}
                    assert max(r['distances'][k] for k in ('near-integer','far-integer'))==18-nerr
            else:
                assert primary=='구현' and sub=={'policy':'허용 연산','본문 구간 밖':'형식','경계 표시':'경계 표시'}[r['reason']]
                if sub=='허용 연산':
                    assert r['ops'][0].split('/')[-1] in note
            ui.checked(task,primary+' 오류 · '+sub+' · '+kind+' · 원본 대조 완료')
            results.append(dict(task=task,language=lang,axis=axes[name],primary=primary,sub=sub,kind=kind,
                outcome=stage,public=r.get('firstPublicFailed') if 'failed' in r else None,
                holdout=r.get('firstHoldoutFailed') if 'failed' in r else None,wrong=r.get('wrongValue'),
                mutationOnly=r.get('mutationOnly'),exceptions=sum(r['errorTypes'].values()) if 'failed' in r else None,
                evidence=note,runId=r['runId']))
        assert seen==set(rows)
        def tally(key,subset):
            return dict(Counter(r[key] for r in subset))
        stats={key:tally(key,results) for key in ('primary','axis','sub','kind','outcome')}
        for key in ('language','axis','kind','outcome'):
            stats[key+'Groups']={v:tally('primary',[r for r in results if r[key]==v]) for v in sorted({r[key] for r in results})}
        stats['caseCounts']={key:sum(r[key] or 0 for r in results) for key in ('wrong','mutationOnly','exceptions','public','holdout')}
        print(json.dumps(stats,ensure_ascii=False))
        (out/'stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
        (out/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
        with (out/'review.csv').open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f)
            w.writerow('과제,언어,영역,주원인,세부 유형,관측 결과,판정,공개 실패,비공개 실패,반환값 불일치,입력 변경만,예외,판단 근거,실행 ID'.split(','))
            w.writerows(r.values() for r in results)


if __name__=='__main__':
    main()
