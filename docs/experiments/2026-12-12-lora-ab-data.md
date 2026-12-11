# LoRA A/B 자료 집계

측정 커밋 cbfb4e1e54f203b5e557d1047b3e991397524713. 시작 2026-12-11T21:04:48+09:00. Windows와 노트북의 추적 파일 변경 없음. 기준선 coding-runs 폴더 확인, runs.jsonl 800줄. finetune 단위 시험 33개 통과.

## 사례 집계

종료 코드 3. 아래는 summary.md 전문이다.

~~~~markdown
# 11차 학습 자료: 틀린 값을 낸 답안을 고쳐 통과한 사례

- 출처: experiments/baseline-2026-12-11
- 조건에 맞는 수정 11건에서 서로 다른 (고치기 전, 고친 뒤) 쌍을 과제당 최대 3개까지 골라 사례 7개.
- 사례가 있는 문제 6개, 과제 6개. 묶음 5개(문제 단위), 나눔 시드 1.
- 흐름별: base 4, basic 3
- 원래 답안을 낸 모델별: llama3.2:3b 5, qwen2.5:3b 2

## 진행 여부

**자료 부족. 학습하지 않고 이 표를 먼저 보고합니다.**

- 사례 7개 (기준 40개 이상)
- 사례가 있는 문제 6개 (기준 10개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 7개 (기준 25개 이상)
- 묶음 1을 평가할 때 학습에 쓸 사례 6개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 4개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 6개 (기준 25개 이상)
- 묶음 4을 평가할 때 학습에 쓸 사례 5개 (기준 25개 이상)

## 쓰지 않은 수정 (별도 집계)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 16
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 21
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 8
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 13

## 묶음별

| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 사례 | 그 사례의 문제 수 | 평가 과제 수 |
|---|---|---|---|
| 0 | 7 | 6 | 10 |
| 1 | 6 | 5 | 10 |
| 2 | 4 | 3 | 10 |
| 3 | 6 | 5 | 10 |
| 4 | 5 | 5 | 10 |

## 문제별

| 묶음 | 문제 | 과제별 사례 수 |
|---|---|---|
| 0 | count-greater | java 0, python 0 |
| 0 | evens-first | java 0, python 0 |
| 0 | has-pair-sum | java 0, python 0 |
| 0 | local-peaks | java 0, python 0 |
| 0 | longest-run | java 0, python 0 |
| 1 | is-palindrome | java 0, python 1 |
| 1 | majority-value | java 0, python 0 |
| 1 | rotate-left | java 0, python 0 |
| 1 | smallest-missing-positive | java 0, python 0 |
| 1 | swap-pairs | java 0, python 0 |
| 2 | chunk-sums | java 0, python 0 |
| 2 | count-distinct | java 0, python 0 |
| 2 | max-adjacent-diff | java 0, python 1 |
| 2 | second-largest | java 0, python 1 |
| 2 | unique-only | java 1, python 0 |
| 3 | insert-position | java 0, python 0 |
| 3 | most-frequent | java 1, python 0 |
| 3 | remove-value | java 0, python 0 |
| 3 | running-sum | java 0, python 0 |
| 3 | sum-evens | java 0, python 0 |
| 4 | collapse-runs | java 0, python 0 |
| 4 | dedupe-first-occurrence | java 0, python 0 |
| 4 | is-sorted | java 0, python 2 |
| 4 | prefix-max | java 0, python 0 |
| 4 | two-sum-indices | java 0, python 0 |

## 사례 출처

| 사례 | 과제 | 실행 | 고치기 전 → 고친 뒤 시도 | 흐름 | 같은 수정이 나온 실행 수 | 공개 반례 수 |
|---|---|---|---|---|---|---|
| 0e952719607e | java-most-frequent | experiments/baseline-2026-12-11 / 20261210T213410Z-java-most-frequent-942b77 | 2 → 3 | basic | 1 | 1 |
| 5eceff6012fc | java-unique-only | experiments/baseline-2026-12-11 / 20261210T232347Z-java-unique-only-d9d2a3 | 2 → 3 | base | 1 | 4 |
| c024d2cac09e | python-is-palindrome | experiments/baseline-2026-12-11 / 20261210T221539Z-python-is-palindrome-380133 | 3 → 4 | basic | 1 | 1 |
| 9b99db42f4e9 | python-is-sorted | experiments/baseline-2026-12-11 / 20261210T233936Z-python-is-sorted-8a4148 | 1 → 2 | base | 2 | 1 |
| 67e8c86d465f | python-is-sorted | experiments/baseline-2026-12-11 / 20261210T234011Z-python-is-sorted-a96a4a | 1 → 2 | basic | 1 | 1 |
| f3e272467d53 | python-max-adjacent-diff | experiments/baseline-2026-12-11 / 20261210T234426Z-python-max-adjacent-diff-47923f | 1 → 2 | base | 3 | 1 |
| 11a58be0cf4d | python-second-largest | experiments/baseline-2026-12-11 / 20261210T235023Z-python-second-largest-a26780 | 1 → 2 | base | 2 | 2 |
~~~~

## 추가 집계

| 묶음 | 사례 | 사례가 있는 과제 | 사례가 있는 문제 | Java 사례 | Python 사례 | 다른 묶음의 학습 사례 |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 7 |
| 1 | 1 | 1 | 1 | 0 | 1 | 6 |
| 2 | 3 | 3 | 3 | 1 | 2 | 4 |
| 3 | 1 | 1 | 1 | 1 | 0 | 6 |
| 4 | 2 | 1 | 1 | 0 | 2 | 5 |

| 원래 모델 | base | basic | diagnose | retry3 |
|---|---|---|---|---|
| gemma2:2b | 0 | 0 | 0 | 0 |
| llama3.2:3b | 4 | 1 | 0 | 0 |
| qwen2.5 | 0 | 0 | 0 | 0 |
| qwen2.5:3b | 0 | 2 | 0 | 0 |

| 과제당 사례 수 | 과제 수 |
|---|---|
| 0 | 44 |
| 1 | 5 |
| 2 | 1 |
| 3 | 0 |

| 대조 항목 | 결과 |
|---|---|
| 틀린 답안과 통과 답안의 해시가 같은 사례 | 0개 |
| A/A와 A/B 문제별 묶음 배정 | 같음 |
| 같은 과제의 A/A 예시와 통과 답안 해시가 일치한 사례 | 6개 |

## 학습 계획

자료 부족으로 실행하지 않음

## 노트북 data 파일 SHA-256

| 파일 | SHA-256 |
|---|---|
| cases.jsonl | 71f4a27b66390e0d25f4312dd3f232a786b4d40b3b8fc4234d2aee95de3995fe |
| fold-0-tasks.txt | 4966dedc3db0b54f862918bee1b6b176d9557b07cef412b020e4e993d4f5a8b5 |
| fold-1-tasks.txt | f05ca60cbcc97b07a5ffec8526e49f04fd13a33fea016c2098acf1d319cddf01 |
| fold-2-tasks.txt | e059ce97c4b6dd4e72951e0b1cbabd2804e4ff84d9527f5d31126653c2e12564 |
| fold-3-tasks.txt | 1a5427e2bda8a2c3278565bd150a57171598a19b8433641bc76758bda96c784d |
| fold-4-tasks.txt | c83b59c43e4ffed7d663733c1b4957c0753ff0423a9ba4580a253fc979ac8620 |
| folds.json | b2744bb8c51ca8b4c01f5f51bd7304d4f014e37da1aaad2842624b8dae546a14 |
| summary.md | 2ef2033e312993512a5a784b84153c40d9a41d9df0807ac6ca09c55aea614bd7 |

## 실행 경위

집계 종료 코드 3에 따라 추가 집계까지 진행했다. 기준과 옵션 변경, 재실행, 학습, 서버 실행, 평가 없음. cases.jsonl은 노트북에만 두었다. 커밋 대상 자료 파일 7개는 Windows 복사 후 SHA-256이 일치했다.

## 실행한 명령

~~~text
git -c safe.directory=D:/Code/OLCA status --porcelain --untracked-files=no
git -c safe.directory=D:/Code/OLCA branch --show-current
Get-Date -Format o
Test-Path experiments/lora-ab
Test-Path docs/experiments/2026-12-12-lora-ab-data.md
git -c safe.directory=D:/Code/OLCA status --porcelain --untracked-files=no
git -c safe.directory=D:/Code/OLCA branch --show-current
git -c safe.directory=D:/Code/OLCA fetch origin claude/pensive-mendel-wqjv1v
git -c safe.directory=D:/Code/OLCA rev-parse cbfb4e1^{commit}
git -c safe.directory=D:/Code/OLCA merge --ff-only cbfb4e1e54f203b5e557d1047b3e991397524713
git -c safe.directory=D:/Code/OLCA rev-parse HEAD
git -c safe.directory=D:/Code/OLCA status --porcelain --untracked-files=no
git -c safe.directory=D:/Code/OLCA bundle create C:\Users\grim6\AppData\Local\Temp\olca-ab-c9df485c935244dda5e34cfed8e66823.bundle refs/heads/claude/pensive-mendel-wqjv1v
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca C:\Users\grim6\AppData\Local\Temp\olca-ab-c9df485c935244dda5e34cfed8e66823.bundle mycom@192.168.0.109:/tmp/olca-ab-c9df485c935244dda5e34cfed8e66823.bundle
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git status --porcelain --untracked-files=no"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git fetch /tmp/olca-ab-c9df485c935244dda5e34cfed8e66823.bundle refs/heads/claude/pensive-mendel-wqjv1v"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git merge --ff-only FETCH_HEAD"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git rev-parse HEAD"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git status --porcelain --untracked-files=no"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && test ! -e experiments/lora-ab && test ! -e docs/experiments/2026-12-12-lora-ab-data.md && test -d experiments/baseline-2026-12-11/coding-runs"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && wc -l < experiments/baseline-2026-12-11/runs.jsonl"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3.12 -m unittest discover -s scripts/finetune -p 'test_*.py'"
ssh -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && /usr/bin/python3.12 scripts/finetune/build-repair-dataset.py --sources experiments/baseline-2026-12-11 --tasks-dir coding-tasks-v2 --out experiments/lora-ab/data"
# 노트북 작업 폴더에서 실행한 추가 집계 명령
/usr/bin/python3.12 -c 'from pathlib import Path
from collections import Counter
import hashlib,json
d=Path("experiments/lora-ab/data")
aa=Path("experiments/lora-aa/data")
rows=lambda p:[json.loads(line) for line in p.read_text().splitlines()]
cases=rows(d/"cases.jsonl")
maps=[json.loads((folder/"folds.json").read_text())["problems"] for folder in (aa,d)]
ex={(x["taskId"],x["bodySha256"]) for x in rows(aa/"examples.jsonl")}
tasks=[x for k in range(5) for x in (d/f"fold-{k}-tasks.txt").read_text().strip().split(",") if x]
per=Counter(c["taskId"] for c in cases)
fold=[]
for k in range(5):
 g=[c for c in cases if c["fold"]==k]
 fold.append([k,len(g),len({c["taskId"] for c in g}),len({c["problem"] for c in g}),sum(c["language"]=="java" for c in g),sum(c["language"]=="python" for c in g),len(cases)-len(g)])
runs=rows(Path("experiments/baseline-2026-12-11/runs.jsonl"))
models=sorted({r["model"] for r in runs}|{str(c["sourceModel"]) for c in cases})
flows=sorted({c["flow"] for c in cases}|{"base","retry3","basic","diagnose"})
cross=Counter((str(c["sourceModel"]),c["flow"]) for c in cases)
diff=[[x,maps[0].get(x),maps[1].get(x)] for x in sorted(maps[0].keys()|maps[1].keys()) if maps[0].get(x)!=maps[1].get(x)]
print(json.dumps(dict(n=len(cases),fold=fold,flows=flows,matrix=[[m,*[cross[m,f] for f in flows]] for m in models],distribution=[sum(per[t]==i for t in tasks) for i in range(4)],same=sum(c["wrongBodySha256"]==c["passBodySha256"] for c in cases),diff=diff,overlap=sum((c["taskId"],c["passBodySha256"]) in ex for c in cases),hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(d.iterdir()) if f.is_file()})))'
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-ab/data/fold-0-tasks.txt experiments\lora-ab\data\fold-0-tasks.txt
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-ab/data/fold-1-tasks.txt experiments\lora-ab\data\fold-1-tasks.txt
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-ab/data/fold-2-tasks.txt experiments\lora-ab\data\fold-2-tasks.txt
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-ab/data/fold-3-tasks.txt experiments\lora-ab\data\fold-3-tasks.txt
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-ab/data/fold-4-tasks.txt experiments\lora-ab\data\fold-4-tasks.txt
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-ab/data/folds.json experiments\lora-ab\data\folds.json
scp -o BatchMode=yes -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-ab/data/summary.md experiments\lora-ab\data\summary.md
~~~

집계 및 보고서 작성 종료 2026-12-11T21:06:06+09:00

## Claude의 해석

위의 기록은 Codex가 실행해 적은 것이고, 아래는 그 기록을 읽은 해석입니다.

### 결과

새 기준선 800회에서 A/B에 쓸 수 있는 사례는 **7개**(문제 6개)입니다. 미리 정한 기준(사례 40, 문제 10, 묶음마다 학습 사례 25)의 어느 것도 채우지 못했습니다. 이 자료로는 A/B 학습을 하지 않습니다.

| 항목 | 값 | 기준 |
|---|---:|---:|
| 사례 | 7 | 40 |
| 사례가 있는 문제 | 6 | 10 |
| 묶음별 학습 사례 | 4~7 | 25 |
| 묶음별 평가용(고정 오답) 사례 | 0, 1, 3, 1, 2 | - |

### 왜 적은가

- 기준선은 온도 0입니다. 같은 모델·과제·흐름은 같은 답을 내므로 서로 다른 수정이 생기지 않습니다. 조건에 맞는 수정 11건이 서로 다른 쌍 7개로 줄었습니다.
- 고쳐서 통과한 실행 가운데 쓸 수 없는 것이 더 많습니다: 공개 사례에서는 틀린 값이 없던 것 21건(보여 줄 반례가 없음), 형식 오류를 고친 것 13건, 컴파일 오류를 고친 것 8건, diagnose 흐름 16건. 이 분류는 11차에서 정한 것 그대로입니다.
- 사례 7개는 모두 3B 모델의 답입니다(llama3.2:3b 5, qwen2.5:3b 2). qwen2.5(7B)는 고쳐서 통과한 사례를 하나도 내지 않았고, gemma2:2b도 0입니다.
- 11차도 같았습니다. 1~9차 기록에서 13개가 나왔고, 온도 0.7로 여섯 배치를 더 돌려 44개를 채웠습니다.

### 함께 확인된 것

- 사례 7개 가운데 6개의 통과 본문은 A/A의 학습 예시에 이미 들어 있습니다. "고친 답"과 "처음부터 맞은 답"이 같은 본문이라는 뜻이므로, A/B의 차이는 통과 본문이 아니라 틀린 본문과 반례를 함께 보여 주는지에서만 나옵니다.
- 묶음 배정은 A/A와 같습니다. 나중에 사례를 더 모아도 같은 묶음으로 견줄 수 있습니다.
- 고정 오답 평가에 쓸 사례는 묶음 0에 없고 전체 7개입니다. 네 칸(A·B × 두 요청 형식)에 7개씩 넣는 평가는 시드 흔들림(8/50)을 생각하면 읽을 수 없습니다.

### 다음 결정에 쓸 판단표

| 선택 | 드는 것 | 얻는 것 | 걸리는 점 |
|---|---|---|---|
| 온도 0.7로 사례 수집(11차 방식) | 11차는 여섯 배치가 필요했음. 수백~천 회 이상 실행 | 기준을 채우면 A/B와 고정 오답 평가 가능 | 11차에서 같은 방식의 A/B는 7 대 6으로 차이가 없었음. 과제 판과 정책 판이 바뀌어 11차 수집 자료는 그대로 쓸 수 없음 |
| 기준을 낮춰 7개로 진행 | 거의 없음 | 없음에 가까움 | 결과를 보기 전에 정한 기준을 결과를 본 뒤 바꾸는 것. 학습 사례 4~7개로는 학습량 자체가 부족 |
| A/B를 미루고 시드 흔들림 범위 측정 | 학습 15회, 평가 150회. 구현 불필요 | 이후 어떤 비교에도 필요한 기준 범위 | 새 질문에 답하지는 않음 |
| A/B 대신 학습량·설정 비교 | 구현 조금. 학습·평가는 A/A와 같은 규모 | "무엇을 바꾸면 새 문제로 옮겨 가나"의 다른 축(에폭, 랭크, 과제당 예시 수) | 예시가 통과 본문뿐이라는 한계는 그대로 |
