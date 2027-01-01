import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from summarize import *
import numpy as np
with open('run02/paired.csv',newline='') as f:X=list(csv.DictReader(f))
lat=np.load('run02/latency_ns.npy')
A=[]
for i,r in enumerate(X):
    a={k:v if k in ['graph','regime','method'] else float(v) for k,v in r.items()}
    a['idx']=i
    assert abs(a['query_ms']-sum(lat[i])/1e6)<1e-6
    A.append(a)
assert len(A)==1280 and len(B)==7920 and len(C)==120
assert s(A,'errors')==s(B,'errors')==0 and s(A,'n')==lat.size
names=dict(sparse='균등 분기',hub='허브 집중',forward='단방향',both='양방향',jump='두 단계씩 매번 계산',reuse='두 단계 경로 재사용',stable='변경 없음',edits='매회 변경')
def fmt(x):return f'{x:,.2f}'
report=[]
def line(t=''):report.append(t)
def table(header):
    line();line('| '+header+' |');line('|'+'---|'*(1+header.count('|')))
def row(*cells):line('| '+' | '.join(map(str,cells))+' |')
line("""# 기억 연결과 추론 실험 · 정형 관계 1차 검증

2027-01-01 · Windows · OLCA 8dd5cf1 작업 폴더에서 독립 실행

**양방향 탐색은 두 그래프에서 모두 검사량과 누적 시간을 줄였다. 중간 경로를 저장하는 추가 이득은 기록이 안정적인 균등 분기 그래프에서 일관되게 관찰됐다.** 새 대상에도 같은 규칙이 작동했지만 문제 하나의 탐색 범위를 고정해 둔 실험이다. 전체 지식량이 늘면 스스로 추론이 개선된다는 결론은 내릴 수 없다.

제안서 8~9쪽의 정형 입력 비교가 대상이다. 고정된 시점과 관계 하나에서 증명 가능한 경로 유무를 판정했다. 언어 모델·사전학습 가중치·Ollama·외부 API를 쓰지 않았다. 사용자 허용에 따라 이 관계 탐색 실험만 LIVE 모니터를 끄고 실행했다.

## 1. 양방향 탐색과 관계 검사량

질의당 평균 검사 건수. 각 깊이에서 다섯 시드와 세 규모의 첫 묶음을 합쳤다. 경로가 없는 질의에서는 깊이가 두 층 사이의 거리를 뜻한다. 양방향은 양쪽 중 현재 후보가 적은 쪽을 확장한다.
""")
table('연결 | 층 간격 | 단방향 | 양방향 | 감소율')
for t,d in product(topos,[4,6,8]):
    r=filt(B,phase='first',topology=t,depth=d)
    a,b=[s(filt(r,method=m),'raw')/s(filt(r,method=m),'n') for m in methods[:2]]
    row(names[t],d,fmt(a),fmt(b),f'{100*(1-b/a):.1f}%')
line("""
인덱스 생성을 포함한 시드당 평균 누적 시간(ms). 1만 → 10만 → 100만 건까지 새 관계만 추가했다. 각 단계에서 첫 질의 묶음 1회, 같은 묶음 7회, 철회 및 복구 후 각각 1회, 최초 대상 재확인 1회로 시드·그래프·방식당 총 53,460건이다. 공통 합성 데이터 생성과 정답 계산, 결과 기록은 제외했다. 인덱스 열은 파일 읽기와 규칙 검사 비용을 포함한다. 최초 규칙 검사는 두 단계 방식에만 적용했다.
""")
table('연결 | 방식 | 인덱스 등 | 질의 | 변경·증거 확인 | 합계 | 최대 프로세스 메모리(MiB)')
for t,m in product(topos,methods):
    tot=[]
    for seed in seeds:
        bc=filt(B,topology=t,method=m,seed=seed); cc=filt(C,topology=t,method=m,seed=seed)
        build=s(cc,'ingest_ms')+cc[0]['rule_ms']
        q=s(bc,'query_ms')
        edit=s(cc,'delete_ms')+s(cc,'restore_ms')+s(cc,'audit_ms')
        tot.append([build,q,edit,build+q+edit])
    row(names[t],names[m],*[fmt(st.mean(z)) for z in zip(*tot)],fmt(max(a['peak_process_mib'] for a in filt(C,topology=t,method=m))))
line("""
역방향 인덱스를 만드는 시간이 추가된다. 독립 프로세스별 구축 시간이 달라 재사용의 작은 차이는 아래의 공유 인덱스 비교로 확인했다.

## 2. 재사용에 드는 비용

1만 건에서 인덱스를 한 번 구성한 뒤 두 방식이 공유했다. 매회 1,620개 동일 질문을 총 32회 반복했다. 매회 두 방식의 순서를 바꿨다. 매회 변경 조건에서는 2회부터 18개 출발점의 관찰을 모두 철회하거나 복구했다. 영향을 받은 구역의 중간 경로를 모두 비웠다. 최종 답 캐시는 없다.

누적 시간은 첫 규칙 확인, 질의, 철회·복구, 캐시 무효화, 마지막 중간 근거 확인을 합산한 시드당 평균(ms)이다. 두 방식에 공통인 인덱스 최초 생성은 제외했다. 절감률이 음수면 재사용에 더 오래 걸린 것이다.
""")
table('연결 | 관찰 변경 | 양방향 | 재사용 | 절감률 | 재사용이 빠른 시드')
for t,r in product(topos,['stable','edits']):
    z=filt(A,graph=t,regime=r,turn=32)
    timeby=[[filt(z,method=m,seed=i)[0]['net_ms'] for i in seeds] for m in ['both','reuse']]
    a,b=map(st.mean,timeby)
    row(names[t],names[r],fmt(a),fmt(b),f'{100*(1-b/a):+.1f}%',str(sum(u>v for u,v in zip(*timeby)))+'/5')
v=filt(A,graph="sparse",regime="stable")
cross=[]
for seed in seeds:
    delta=[s(filt(v,turn=k,method='both',seed=seed),'net_ms')-s(filt(v,turn=k,method='reuse',seed=seed),'net_ms') for k in range(1,33)]
    cross.append(next((k+1 for k in range(32) if min(delta[k:])>0),None))
line(f"\n변경 없는 균등형에서 시드별로 누적 재사용 시간이 양방향보다 짧아진 뒤 마지막까지 유지된 시점은 차례로 {', '.join(map(str,cross))}번째 묶음이다. 한 묶음은 1,620개 질의다. 이는 개별 질문의 반복 횟수나 다른 데이터에 적용할 보편적인 기준이 아니다.")
line("""
첫 묶음과 반복 시 질의 지연(µs). 규칙 검사·수정 시간을 제외하고 다섯 시드의 개별 질의 시간을 합쳐 계산했다. 첫 묶음 안에서도 앞선 질의가 만든 중간 경로가 재사용될 수 있다.
""")
table('연결 | 변경 | 방식 | 첫 묶음 중앙값 | 첫 묶음 P95 | 2~32회 중앙값 | 2~32회 P95')
for t,r,m in product(topos,['stable','edits'],['both','reuse']):
    z=filt(A,graph=t,regime=r,method=m)
    values=[]
    for first in [True,False]:
        vals=lat[[v['idx'] for v in z if (v['turn']==1)==first]]
        values.extend(np.percentile(vals,[50,95])/1000)
    row(names[t],names[r],names[m],*map(fmt,values))
line("""
## 3. 새 대상과 철회된 근거

탐색기가 받은 원자료와 별도로 비트 집합 기반 동적 계획법으로 도달 가능성을 계산했다. 답변은 경로가 확인되면 ‘도출’, 찾지 못하면 ‘자료 부족’이다. 자료 부족을 거짓으로 해석하지 않았다. 아래 수치는 동일 질의를 모델별로 중복 합산하지 않도록 재사용 방식 하나만 집계했다. 기존 대상은 1만 건 시점에 고정한 질문을 그대로 사용했다.
""")
table('관계 수 | 질문 | 전체 | 도출 | 자료 부족 | 기준 불일치')
for n,p in product([10000,100000,1000000],['first','old','retracted','restored']):
    if p=='old' and n==10000:continue
    z=filt(B,size=n,method='reuse',phase=p)
    total,ans,err=metrics(z)
    row(f'{n:,}',dict(first='새 대상',old='기존 대상',retracted='철회 후',restored='복구 후')[p],*[f'{x:,.0f}' for x in (total,ans,total-ans,err)])
line(f"""
- 최초 묶음의 답변률은 66.67%다. 시드·그래프·규모마다 도출 가능 1,080개와 자료 부족 540개를 의도적으로 선택했다. 두 상태 구분은 모든 방식에서 기준과 일치했고 답변 중 오답은 없었다.
- 철회로 기존에 도출 가능했던 {s(filt(C,method='reuse'),'changed'):,.0f}개가 자료 부족으로 바뀌었다. 이 중 철회된 답을 계속 반환한 경우는 0건이다. 복구 시에도 불일치가 없었다.
- 첫 비교 {s(B,'n'):,.0f}건과 공유 인덱스 추가 비교 {s(A,'n'):,.0f}건은 반복·비교군 포함 실행 수다. 서로 다른 질문 수로 해석할 수 없다.
- 첫 비교의 규칙 검사는 고정된 일치·반례·미확인 표본을 사용한 절차 점검이다. 추가 비교에서는 무작위 정수 세 개에 각각 크기 비교와 거리 조건을 적용했다. 관계마다 예시 3개로 두 단계 추이성 후보를 만들고 별도 100개 중 미확인 10개를 제외했다. 80개 이상 일치하고 반례가 없어야 승인했다. 크기 비교는 모든 시드에서 90개 일치, 거리 조건은 시드마다 반례 18~27개로 기각했다. 추이성을 후보로 두는 구조 자체는 사람이 지정했다.

## 4. 범위와 한계

- 데이터는 9개 층, 층마다 32개 대상, 구역당 512개 관찰로 구성했다. 균등형은 출발점마다 두 갈래, 허브형은 일부 지점에 최대 14갈래와 다수의 유입을 배치했다. 단계별로 새로 추가된 완전한 구역 18개를 골랐다. 질의는 4·6·8층 떨어져 있으며 최종 답을 직접 잇는 관찰은 없다. 두 단계 경로만 저장하고 중간 지점으로 근거를 추적한다.
- 규모를 키울 때 분리된 구역을 추가했다. 한 구역 자체의 복잡도 증가는 검증하지 않았다. 새로운 개체 ID와 기존 개체 보존은 확인했으나 새 관계 조합, 임의 그래프의 순환·충돌, 자연어 해석, 자율 개념 학습, RAG 대조는 미측정이다. 허브형의 작은 시간 차이는 실행 환경 변화에 민감하다.
- AMD Ryzen 5 5600, Windows 11, Python 3.12.10, NumPy 2.2.6, psutil 7.2.2. RTX 4060은 연산에 사용하지 않았다. 물리 메모리는 약 48GB로 제안서의 32GB와 다르며 한도 설정은 하지 않았다. 메모리는 Windows 프로세스 최대 작업 집합이다.
- D 드라이브 WDC WD10PURX HDD에 관계 파일을 저장하고, 관계 하나당 32비트 정수 두 개를 읽었다. 100만 건에서 인덱스 입력 8,000,000바이트는 논리량이다. 물리 디스크 읽기량과 OS 캐시 적중률은 미측정이다. 질의는 메모리에서 처리했다. 시간은 단일 PC에서 perf_counter_ns로 측정했다.
- 시드 101, 202, 303, 404, 505. 첫 실행 17:46:47~17:47:44 KST. 추가 비교는 처음에 내장 Python이 같은 폴더의 bench 모듈을 찾지 못해 측정 전에 종료됐다. 실험 디렉터리를 불러오기 경로에 지정한 뒤 실행해 17:48:27 KST에 완료했다. 기존 OLCA 코드는 변경하지 않았다.

## 기록

- bench.py, run01/run.json, run01/*_batches.csv, run01/*_costs.csv와 원자료 .bin
- stress.py, run02/paired.csv, run02/latency_ns.npy, run02/rule_validation.csv
- summarize.py와 report.py는 기록 집계용이다. 재실행하려면 실험 소스만 새 폴더에 복사해 python -B bench.py run01, python -B stress.py, python -B report.py 순서로 실행한다. 기존 결과 폴더는 덮어쓰지 않는다.
""")
Path("결과.md").write_text("\n".join(report),encoding='utf8')
print('\n'.join(x for x in report if x.startswith('|') and not x.startswith('|---')))
