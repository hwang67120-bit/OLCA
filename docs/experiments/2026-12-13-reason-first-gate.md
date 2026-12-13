# 풀이 선행 관문 36회

## 측정 환경

- 기준 커밋 `da7baab85d88bd6b87be65f3129edaea4e958c05` · 추적 파일 변경 없음
- Windows `D:\Code\OLCA` · 작업 브랜치 `claude/pensive-mendel-wqjv1v`
- 노트북 `/home/mycom/work/olca-rerun-h3WWDymx/code` · detached HEAD · Docker `olca-rerun-verifier:local`
- 시작 2026-12-13 17:27:56 KST · 종료 17:45:34 KST · 경과 17분 38초
- Ollama `http://192.168.0.6:11434` · 버전 0.40.22
- 실행 36회 · 건너뜀 0회 · 재개 0회 · 본 측정 미실행

| 모델 | digest (api/tags 및 smoke/conditions.json) |
|---|---|
| qwen2.5:3b | 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b |
| gemma2:2b | 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7 |
| llama3.2:3b | a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72 |

## 시험 결과

| 시험 | 전체 | 통과 | 실패 | 오류 | 건너뜀 |
|---|---:|---:|---:|---:|---:|
| PythonCodingRunnerTest | 12 | 12 | 0 | 0 | 0 |
| CodingRunCliTest | 14 | 14 | 0 | 0 | 0 |
| CodingRunnerTest | 50 | 49 | 0 | 0 | 1 |
| Java 합계 | 76 | 75 | 0 | 0 | 1 |
| ml/tests | 81 | 81 | 0 | 0 | 0 |

노트북에서 17:13:21~17:24:00에 시험했습니다. Gradle은 10분 31초에 BUILD SUCCESSFUL, Python은 6.397초에 OK였습니다. 모니터 브랜치 보존 후 같은 커밋에서 확인 명령을 반복했습니다. Gradle은 UP-TO-DATE, Python은 7.285초에 81개 OK였습니다. Java 집계 원본은 build/test-results/test/TEST-*CodingRun*.xml입니다.

## 실행 명령 및 종료 코드

별도 표기한 첫 병합 실패를 제외하고 아래 명령의 종료 코드는 0입니다. Windows에서 `g`는 `git -c safe.directory=D:/Code/OLCA`입니다. Git 작성자 설정은 각 명령에만 이전 커밋의 이름·메일을 지정했습니다.

### Windows 준비

~~~text
g status --short
g rev-parse --abbrev-ref HEAD
g diff --stat
g fetch origin claude/pensive-mendel-wqjv1v
g merge --ff-only --no-overwrite-ignore da7baab    # 종료 코드 1
g stash push --include-untracked -m "OLCA developer test monitor before da7baab" -- ml/src/olca_ml/evaluation/run_matrix.py src/main/java/com/example/olca/coding/cli/CodingRunCli.java src/main/java/com/example/olca/coding/cli/OllamaHttpModel.java src/test/java/com/example/olca/coding/cli/LiveAnswerTest.java tools/test-live/app.js tools/test-live/style.css tools/test-live/index.html tools/test-live/monitor.py tools/test-live/test_monitor.py tools/test-live/README.md tools/test-live/watch.ps1
g fetch origin claude/pensive-mendel-wqjv1v
g merge --ff-only --no-overwrite-ignore da7baab85d88bd6b87be65f3129edaea4e958c05
g rev-parse HEAD
g bundle create $src HEAD ^0b8f064
scp -i $key -o BatchMode=yes $src ${target}:/tmp/olca-da7baab-20261213-rcd9h68ncs.bundle
~~~

### 노트북 준비와 시험

~~~sh
cd /home/mycom/work/olca-rerun-h3WWDymx/code
git fetch /tmp/olca-da7baab-20261213-rcd9h68ncs.bundle HEAD
git diff --name-only --diff-filter=A HEAD FETCH_HEAD | while read -r f; do if [ -e "$f" ] || [ -L "$f" ]; then echo "$f"; test ! -L "$f"; test "$(git hash-object --no-filters "$f")" = "$(git rev-parse "FETCH_HEAD:$f")"; fi; done
git merge -q --ff-only FETCH_HEAD
git rev-parse HEAD
git status -sb -uno
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"; export PATH="$JAVA_HOME/bin:$PATH"; export PYTHONDONTWRITEBYTECODE=1; export VERIFY_IMAGE_NAME=olca-rerun-verifier:local;
./gradlew --offline test --tests '*CodingRun*'
/usr/bin/python3.12 -c 'from pathlib import Path; import xml.etree.ElementTree as E; print([(x.get("name"),x.get("tests"),x.get("failures"),x.get("errors"),x.get("skipped")) for x in [E.parse(f).getroot() for f in Path("build/test-results/test").glob("TEST-*CodingRun*.xml")]])'
/usr/bin/python3.12 -m unittest discover -s ml/tests -p "test_*.py" 2>&1 | tail -6
curl -fsS http://192.168.0.6:11434/api/version; echo; curl -fsS http://192.168.0.6:11434/api/tags | /usr/bin/python3.12 -c 'import json,sys; print({x["name"]:x["digest"] for x in json.load(sys.stdin)["models"] if x["name"] in ("qwen2.5:3b","gemma2:2b","llama3.2:3b")})'
~~~

### Windows 모니터 보존과 복귀

첫 병합에서 모니터가 변경한 run_matrix.py, CodingRunCli.java, OllamaHttpModel.java가 겹쳤습니다. 수정 3개와 신규 8개를 stash에 보관했습니다. 두 환경의 빨리 감기 후 별도 브랜치에서 11개 파일을 복원했고 stash와 커밋의 파일 해시가 모두 일치했습니다.

~~~text
g status --short
g rev-parse --abbrev-ref HEAD
g diff --stat
g switch -c codex/dev-monitor 321411d3949c1beca16d27f89f1fc7bc838106fb
g stash apply 4217e3adb15132f92a3dd08be18ce65ad52162f2
g add -- ml/src/olca_ml/evaluation/run_matrix.py src/main/java/com/example/olca/coding/cli/CodingRunCli.java src/main/java/com/example/olca/coding/cli/OllamaHttpModel.java src/test/java/com/example/olca/coding/cli/LiveAnswerTest.java tools/test-live/app.js tools/test-live/style.css tools/test-live/index.html tools/test-live/monitor.py tools/test-live/test_monitor.py tools/test-live/README.md tools/test-live/watch.ps1
g commit -m "실시간 개발자 테스트 모니터 (작업 중, 측정 브랜치에는 아직 합치지 않음)"
g push -u origin codex/dev-monitor
g ls-remote origin refs/heads/codex/dev-monitor
g switch claude/pensive-mendel-wqjv1v
g status --short
g merge --ff-only da7baab
g rev-parse HEAD refs/stash
~~~

전환 전 및 복귀 직후 status --short 출력은 아래와 같습니다. 브랜치 이름은 claude/pensive-mendel-wqjv1v였고 diff --stat 출력은 비어 있었습니다.

~~~text
?? .codex-attachments/
?? ollama-install.sh
~~~

모니터 커밋은 `df5b2ec6fd72ff1f8a5f4a7707344241bee97a63`입니다. 해당 브랜치에 실험 결과와 위 미추적 항목은 포함하지 않았습니다. 개발자 모드는 답안 요청의 stream을 켜고 응답 조각과 판정 이벤트를 표시합니다. 관문에서는 모니터를 사용하지 않았습니다.

### 노트북 관문 및 집계

각 SSH 세션에서 앞의 환경 변수를 설정하고 pipefail을 사용했습니다.

~~~sh
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
test -n "$CP"
date -Is
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models qwen2.5:3b,gemma2:2b,llama3.2:3b --evidence off --self-check select3,plan-select3 --fresh-model --temperature 0.8 --seeds 201 --tasks python-smallest-missing-positive,java-rotate-left,python-rotate-left,java-is-palindrome,python-chunk-sums,java-count-distinct --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/reason-first/smoke
date -Is
wc -l experiments/reason-first/smoke/runs.jsonl
/usr/bin/python3.12 ml/run.py analysis.select_flow_report --runs experiments/reason-first/smoke --out experiments/reason-first/smoke-report | wc -l
/usr/bin/python3.12 ml/run.py analysis.time_breakdown --runs experiments/reason-first/smoke --out experiments/reason-first/smoke-time | wc -l
git status --porcelain -uno
~~~

### 기록 대조 및 전송

노트북에서 아래 명령으로 집계 항목을 확인했습니다. prompt.txt는 지정된 문구의 포함 여부만 출력했습니다.

~~~sh
/usr/bin/python3.12 -c 'import json
from pathlib import Path
from collections import Counter
base=Path("experiments/reason-first/smoke")
def rows(p):
 return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
rr=rows(base/"runs.jsonl")
root=base/"coding-runs"
info={"count":len(rr),"states":dict(Counter(x["status"] for x in rr)),"flows":{},"prompts":{}}
for f in ["select3","plan-select3"]:
 group=[x for x in rr if x["selfCheck"]==f]
 info["flows"][f]=[len(group),sum(x.get("reasoningFirst") is True for x in group),sum(x.get("reasoningFirst") is False for x in group)]
 for x in group:
  p=root/x["runId"]/"attempt-1/prompt.txt"
  if p.is_file():
   txt=p.read_text()
   info["prompts"][f]=[x["runId"],"풀이를 말로 먼저 씁니다" in txt,"그 밖의 설명은 쓰지 않습니다" in txt]
   break
info["judge"]=None
for x in rr:
 if not x["taskId"].startswith("java-"):continue
 d=root/x["runId"]
 a,b=[d/("attempt-%d/judge"%i) for i in (1,2)]
 if not (a.is_dir() and b.is_dir()):continue
 vs=[(j/"toolchain-version.txt").read_bytes() if (j/"toolchain-version.txt").is_file() else None for j in (a,b)]
 st=a/"stage-times.txt"; pre=a/"run/preflight.log"
 info["judge"]={"id":x["runId"],"bytes":[len(v) if v is not None else None for v in vs],"equal":vs[0] is not None and vs[0]==vs[1],"names":[p.name for p in d.rglob("*version.*") if p.is_file()],"direct":[p.name for p in d.glob("*version.*") if p.is_file()],"steps":[l.split()[0] if l.split() else "" for l in st.read_text().splitlines()] if st.is_file() else None,"pre":pre.open().readline().rstrip() if pre.is_file() else None}
 break
old=Path("experiments/select-flow/smoke2/runs.jsonl")
info["oldExists"]=old.exists()
info["pairs"]=[]
def key(r):return tuple(r[k] for k in ("model","taskId","seed","selfCheck"))
if old.exists():
 for a in rows(old):
  for b in rr:
   if b["selfCheck"]=="select3" and key(a)==key(b):
    info["pairs"].append([*key(b),a["status"],a["seconds"],b["status"],b["seconds"]])
print(json.dumps(info,ensure_ascii=False))'
cd experiments/reason-first/smoke/coding-runs/20261213T083021Z-java-is-palindrome-c0e724
wc -c attempt-1/judge/run/preflight.log
wc -l attempt-{1,2}/judge/stage-times.txt
cut -d " " -f1 attempt-2/judge/stage-times.txt
~~~

Windows에서 아래 경로별로 결과 파일만 전송했습니다. 노트북 sha256sum과 Windows hashlib.sha256이 7개 파일 모두 일치했습니다.

~~~text
scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i $key $host:$wd/experiments/reason-first/smoke/conditions.json $host:$wd/experiments/reason-first/smoke/summary.json $host:$wd/experiments/reason-first/smoke/summary.md experiments/reason-first/smoke/
scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i $key $host:$wd/experiments/reason-first/smoke-report/select-flow.md $host:$wd/experiments/reason-first/smoke-report/select-flow.json experiments/reason-first/smoke-report/
scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i $key $host:$wd/experiments/reason-first/smoke-time/time.md $host:$wd/experiments/reason-first/smoke-time/time.json experiments/reason-first/smoke-time/
~~~

## 확인 결과 a~g

집계 원본은 `experiments/reason-first/` 아래에 있습니다.

**a.** smoke/runs.jsonl 36줄 중 ENV_UNVERIFIABLE 0건, RUN_ERROR 0건입니다. PASS_FIRST_TRY 10건, PASS_SELECTED 6건, FAIL_AFTER_RETRY 16건, RULE_VIOLATION 4건입니다.

**b.** smoke/runs.jsonl의 reasoningFirst 값입니다.

| 흐름 | 실행 | true | false | 일치 |
|---|---:|---:|---:|---|
| select3 | 18 | 0 | 18 | 18/18 |
| plan-select3 | 18 | 18 | 0 | 18/18 |

**c.** 아래 흐름별 집계의 ‘응답 쪽 기록’ 표에 모델·흐름별 길이 제한 건수와 응답 하나의 평균 출력 토큰을 수록했습니다.

**d.** 각 실행의 attempt-1/prompt.txt에서 두 문구의 포함 여부만 확인했습니다.

| 흐름 | 실행 ID | 풀이를 말로 먼저 씁니다 | 그 밖의 설명은 쓰지 않습니다 |
|---|---|---|---|
| select3 | 20261213T082758Z-python-smallest-missing-positive-199008 | 없음 | 있음 |
| plan-select3 | 20261213T082810Z-python-smallest-missing-positive-fab963 | 있음 | 없음 |

**e.** Java 실행 `20261213T083021Z-java-is-palindrome-c0e724`을 확인했습니다.

- attempt-1/judge/toolchain-version.txt와 attempt-2/judge/toolchain-version.txt는 각각 205바이트이며 내용이 일치했습니다.
- 실행 폴더 바로 아래에서 이름에 version.이 포함된 파일은 `image-id.txt.java-version.99a5dc5f21912fb2f30d4a6bcbb305b3928c94e9eb69eafc1cc4671f1094c332`입니다. 하위 판정 폴더에는 toolchain-version.txt와 policy-version.txt가 있습니다.
- attempt-1/judge/stage-times.txt는 4줄입니다. 순서는 image, prepare, run, end입니다.
- attempt-1/judge/run/preflight.log는 0바이트입니다. 첫 줄이 없습니다.

**f.** smoke-time/time.md의 시간 기록이 없는 실행은 0회입니다.

**g.** experiments/select-flow/smoke2/runs.jsonl과 모델·과제·시드·흐름이 일치하는 실행 1건입니다.

| 모델 | 과제 | 시드 | 흐름 | smoke2 status | smoke2 seconds | 이번 status | 이번 seconds |
|---|---|---:|---|---|---:|---|---:|
| qwen2.5:3b | python-rotate-left | 201 | select3 | FAIL_AFTER_RETRY | 28.8 | FAIL_AFTER_RETRY | 25.0 |

## 흐름별 집계

원본 `smoke-report/select-flow.md`

## 흐름별

| 모델 | 흐름 | 실행 | 시드 | 최종 통과 평균 (시드별) | 1차 통과 | 통과한 시도 번호별 수 | 냈지만 비공개 실패 | 생성 중단된 후보 | 실행당 받은 답 평균 | 상태별 수 |
|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| gemma2:2b | select3 | 6 | 1 | 2.0 (2) | 1 | 1번째 1, 2번째 1 | 1 | 0 | 2.17 | FAIL_AFTER_RETRY 4, PASS_FIRST_TRY 1, PASS_SELECTED 1 |
| gemma2:2b | plan-select3 | 6 | 1 | 2.0 (2) | 2 | 1번째 2 | 1 | 0 | 2.0 | FAIL_AFTER_RETRY 4, PASS_FIRST_TRY 2 |
| llama3.2:3b | select3 | 6 | 1 | 2.0 (2) | 1 | 1번째 1, 3번째 1 | 1 | 0 | 2.17 | FAIL_AFTER_RETRY 2, PASS_FIRST_TRY 1, PASS_SELECTED 1, RULE_VIOLATION 2 |
| llama3.2:3b | plan-select3 | 6 | 1 | 3.0 (3) | 1 | 1번째 1, 2번째 1, 3번째 1 | 0 | 0 | 2.5 | FAIL_AFTER_RETRY 3, PASS_FIRST_TRY 1, PASS_SELECTED 2 |
| qwen2.5:3b | select3 | 6 | 1 | 3.0 (3) | 3 | 1번째 3 | 0 | 0 | 1.67 | FAIL_AFTER_RETRY 2, PASS_FIRST_TRY 3, RULE_VIOLATION 1 |
| qwen2.5:3b | plan-select3 | 6 | 1 | 4.0 (4) | 2 | 1번째 2, 2번째 1, 3번째 1 | 0 | 0 | 1.83 | FAIL_AFTER_RETRY 1, PASS_FIRST_TRY 2, PASS_SELECTED 2, RULE_VIOLATION 1 |

## 같은 과제·시드끼리

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 통과 | A만 통과 (문제 수) | B만 통과 (문제 수) | 시드별 통과 A : B |
|---|---|---|---:|---:|---|---|---|
| gemma2:2b | plan-select3 | select3 | 6 | 2 | 0 (0) | 0 (0) | 201 → 2 : 2 |
| llama3.2:3b | plan-select3 | select3 | 6 | 1 | 2 (2) | 1 (1) | 201 → 3 : 2 |
| qwen2.5:3b | plan-select3 | select3 | 6 | 3 | 1 (1) | 0 (0) | 201 → 4 : 3 |

## 1번째 답만 놓고 (같은 과제·시드끼리)

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 1차 통과 | A만 1차 통과 | B만 1차 통과 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | select3 | 6 | 1 | 1 | 0 |
| llama3.2:3b | plan-select3 | select3 | 6 | 0 | 1 | 1 |
| qwen2.5:3b | plan-select3 | select3 | 6 | 2 | 0 | 1 |

## 응답 쪽 기록

| 모델 | 흐름 | 길이 제한에 잘린 응답 | 응답 하나의 평균 출력 토큰 | 형식 오류가 난 답 | 말로 먼저로 기록된 실행 |
|---|---|---:|---:|---:|---:|
| gemma2:2b | select3 | 0 | 72.0 | 0 | 0 |
| gemma2:2b | plan-select3 | 0 | 96.7 | 0 | 6 |
| llama3.2:3b | select3 | 0 | 81.8 | 0 | 0 |
| llama3.2:3b | plan-select3 | 1 | 222.5 | 0 | 6 |
| qwen2.5:3b | select3 | 0 | 54.9 | 3 | 0 |
| qwen2.5:3b | plan-select3 | 0 | 110.8 | 0 | 6 |

## 시간 집계

원본 `smoke-time/time.md`

## 모델·흐름·언어별 합계

| 모델 | 흐름 | 언어 | 실행 | 받은 답 | 실행당 초 | 전체 초 | 모델 초 | 판정 초 | 나머지 초 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | java | 3 | 5 | 35.1 | 105.3 | 32.3 | 67.1 | 5.9 |
| gemma2:2b | plan-select3 | python | 3 | 7 | 27.0 | 81.0 | 46.9 | 28.1 | 6.0 |
| gemma2:2b | select3 | java | 3 | 6 | 38.5 | 115.6 | 37.0 | 72.7 | 5.9 |
| gemma2:2b | select3 | python | 3 | 7 | 25.3 | 76.0 | 38.6 | 31.2 | 6.1 |
| llama3.2:3b | plan-select3 | java | 3 | 9 | 50.6 | 151.7 | 57.6 | 87.9 | 6.2 |
| llama3.2:3b | plan-select3 | python | 3 | 6 | 29.2 | 87.5 | 53.1 | 28.4 | 6.0 |
| llama3.2:3b | select3 | java | 3 | 6 | 40.8 | 122.3 | 41.8 | 74.2 | 6.3 |
| llama3.2:3b | select3 | python | 3 | 7 | 23.0 | 69.0 | 39.1 | 23.3 | 6.6 |
| qwen2.5:3b | plan-select3 | java | 3 | 5 | 27.2 | 81.7 | 21.2 | 54.6 | 5.9 |
| qwen2.5:3b | plan-select3 | python | 3 | 6 | 20.2 | 60.5 | 28.2 | 26.3 | 6.0 |
| qwen2.5:3b | select3 | java | 3 | 3 | 19.3 | 58.0 | 12.7 | 39.5 | 5.8 |
| qwen2.5:3b | select3 | python | 3 | 7 | 16.2 | 48.7 | 26.0 | 16.9 | 5.8 |

## 요청 하나에 드는 시간 (초)

| 모델 | 흐름 | 언어 | 요청 | 모델 내리기 | 요청~응답 | 그중 모델 올리기 | 그중 프롬프트 읽기 | 그중 답 생성 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | java | 5 | 3.41 | 3.05 | 1.43 | 0.15 | 1.41 |
| gemma2:2b | plan-select3 | python | 7 | 4.56 | 2.14 | 1.44 | 0.15 | 0.53 |
| gemma2:2b | select3 | java | 6 | 3.35 | 2.82 | 1.8 | 0.13 | 0.85 |
| gemma2:2b | select3 | python | 7 | 3.19 | 2.33 | 1.61 | 0.15 | 0.51 |
| llama3.2:3b | plan-select3 | java | 9 | 2.45 | 3.95 | 1.79 | 0.22 | 1.92 |
| llama3.2:3b | plan-select3 | python | 6 | 4.48 | 4.37 | 1.42 | 0.2 | 2.72 |
| llama3.2:3b | select3 | java | 6 | 4.48 | 2.49 | 1.43 | 0.18 | 0.86 |
| llama3.2:3b | select3 | python | 7 | 2.71 | 2.87 | 1.84 | 0.22 | 0.78 |
| qwen2.5:3b | plan-select3 | java | 5 | 1.18 | 3.06 | 2.02 | 0.21 | 0.78 |
| qwen2.5:3b | plan-select3 | python | 6 | 1.14 | 3.57 | 2.02 | 0.22 | 1.31 |
| qwen2.5:3b | select3 | java | 3 | 1.26 | 2.99 | 2.01 | 0.2 | 0.67 |
| qwen2.5:3b | select3 | python | 7 | 0.96 | 2.75 | 2.03 | 0.2 | 0.48 |

## 판정 하나에 드는 시간 (초)

| 모델 | 흐름 | 언어 | 판정 | 이미지 확인·도구 버전 | 준비 | 답안 컴파일·실행 | 비교 |
|---|---|---|---:|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | java | 5 | 1.59 | 0.74 | 9.77 | 1.31 |
| gemma2:2b | plan-select3 | python | 7 | 1.12 | 0.74 | 1.41 | 0.74 |
| gemma2:2b | select3 | java | 6 | 1.36 | 1.19 | 8.97 | 0.6 |
| gemma2:2b | select3 | python | 7 | 1.03 | 0.76 | 1.8 | 0.87 |
| llama3.2:3b | plan-select3 | java | 9 | 1.0 | 1.02 | 7.46 | 0.29 |
| llama3.2:3b | plan-select3 | python | 6 | 1.77 | 0.75 | 1.42 | 0.8 |
| llama3.2:3b | select3 | java | 6 | 1.27 | 0.78 | 9.57 | 0.74 |
| llama3.2:3b | select3 | python | 6 | 0.96 | 0.79 | 1.48 | 0.67 |
| qwen2.5:3b | plan-select3 | java | 5 | 1.35 | 0.75 | 8.02 | 0.8 |
| qwen2.5:3b | plan-select3 | python | 6 | 1.45 | 0.74 | 1.42 | 0.78 |
| qwen2.5:3b | select3 | java | 3 | 2.15 | 0.74 | 9.71 | 0.57 |
| qwen2.5:3b | select3 | python | 4 | 1.24 | 0.8 | 1.42 | 0.76 |

## 예상과 다른 점 및 미실행 항목

- 첫 Windows 병합은 종료 코드 1로 중단됐습니다. stash 보관 후 병합은 완료됐습니다.
- 확인한 Java 실행의 1차 단계 목록에는 compare가 없었고 빈 preflight.log의 첫 줄은 확인할 수 없었습니다.
- select-flow.md의 표 아래에는 1차 요청이 같다는 문장이 있습니다. 확인한 두 prompt.txt의 지정 문구 포함 여부는 d 표와 같이 달랐습니다.
- Java 시험 1개는 건너뛰었습니다. 지정된 관문과 두 집계는 모두 끝났습니다. 본 측정은 실행하지 않았습니다.

## Claude의 해석

위 내용은 Codex의 보고이고, 아래는 제가 `experiments/reason-first/smoke-time/time.json`과 `smoke-report/`의 수치를 읽고 계산한 것입니다. 실행 기록 원본(`smoke/coding-runs`)은 이 저장소에 올라오지 않아 보지 못했습니다.

### 관문 판정

| 확인한 것 | 결과 | 근거 |
|---|---|---|
| 환경 문제·실행 오류 | 0회 | 위 Codex 표 |
| 새 흐름이 켜졌는지 | `plan-select3` 18회 모두 켜짐, `select3` 18회 모두 꺼짐 | 위 Codex 표 (`reasoningFirst`) |
| 판정 속도 개선(`da7baab`)이 동작하는지 | 도구 버전 기록이 답안 사이에 같고, 단계 시각 기록이 모두 있음 | 위 Codex 표 |
| 시간 기록 누락 | 0회 | `time.json`의 `runsWithoutTimes` |

관문은 통과입니다. 본 측정을 막는 문제는 없습니다.

### 통과 수는 아직 읽지 않습니다

과제 6개, 시드 1개입니다. 최종 통과가 qwen2.5:3b 3 → 4, gemma2:2b 2 → 2, llama3.2:3b 2 → 3으로 나왔지만 과제 하나 차이이고, 이 크기에서는 방향도 말할 수 없습니다. 눈여겨볼 것은 통과 수가 아니라 아래 두 가지입니다.

- 답 하나의 출력 토큰이 늘었습니다: qwen2.5:3b 54.9 → 110.8, gemma2:2b 72.0 → 96.7, llama3.2:3b 81.8 → 222.5. 풀이 글을 실제로 쓰고 있다는 뜻입니다.
- llama3.2:3b에서 길이 제한(1024 토큰)에 잘린 답이 1개 나왔습니다. 본 측정에서 이 수가 많으면 "말로 먼저"가 답을 자르는 쪽으로 작용하는 것이므로 따로 봅니다.

### 시간이 어디에 드는가 (36회, 합계 1,057초)

`time.json`의 행을 더한 값입니다.

| 덩어리 | 초 | 비중 |
|---|---:|---:|
| **판정** | 550 | 52% |
| · 답안 컴파일·실행 단계 | 351 | 33% |
| · 이미지 확인·도구 버전 | 91 | 9% |
| · 준비 | 58 | 5% |
| · 비교 | 51 | 5% |
| **모델** | 435 | 41% |
| · 모델 내리기 | 209 | 20% |
| · 모델 올리기 | 128 | 12% |
| · 답 생성 | 81 | 8% |
| · 프롬프트 읽기 | 14 | 1% |
| **나머지**(실행기 띄우기 등) | 73 | 7% |

- **모델이 답을 만드는 시간은 전체의 8%입니다.** "글자만 만드는데 왜 오래 걸리나"의 답은, 글자를 만드는 데는 오래 걸리지 않고 그 앞뒤에서 오래 걸린다는 것입니다.
- **가장 큰 덩어리는 Java 답안의 컴파일·실행 단계입니다.** 판정 하나에 Java는 7.5~9.8초, Python은 1.4초입니다(위 "판정 하나에 드는 시간" 표). Java 판정 34개에 396초, Python 판정 36개에 154초가 들었습니다.
- **다음은 요청마다 모델을 내렸다 올리는 것입니다.** 내리기와 올리기를 합쳐 337초(32%)입니다. `--fresh-model`의 값입니다.
- 메모리가 새는 흔적은 이번에도 없습니다. 이 관문에서는 실행이 36회뿐이라 새로 확인한 것은 아니고, 이전 기록에서 확인한 내용(`docs/run-time.md`)이 그대로입니다.

이 표를 보고 한 개선과 하지 않은 것은 `docs/run-time.md`에 적었습니다.

### 보고서 도구의 틀린 문장

Codex가 짚은 대로, 집계 도구의 표 아래 문장 "같은 시드라도 두 흐름의 1차 답은 같은 요청입니다"는 `select3`과 `plan-select3` 사이에서는 틀립니다. 지시문이 달라 1번째 답부터 다른 요청입니다. 제가 새 흐름을 넣으면서 이 문장을 고치지 않았습니다. 도구와 `docs/select-flow.md`를 고쳤고, 이미 올라온 `smoke-report/report.md`의 문장은 그대로 두었습니다.

### 실시간 모니터 브랜치

`codex/dev-monitor`(`df5b2ec`)는 제가 검토하지 않았고 이 브랜치에 합치지 않았습니다. `run_matrix.py`, `CodingRunCli.java`, `OllamaHttpModel.java`를 고치는 변경이라 측정 경로에 닿습니다. 본 측정은 이 브랜치 없이 돌립니다.
