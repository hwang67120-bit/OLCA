# OLCA 정리 후 실행 확인

2026-12-16 KST · claude/pensive-mendel-wqjv1v · 0f49770bf68df73353bdfebe8e56fc6d4cdd8127

Windows D:\Code\OLCA와 노트북 /home/mycom/work/olca-rerun-h3WWDymx/code에서 확인했다. 지정에 따라 개발자 모니터를 켜지 않았고 codex/dev-monitor를 사용하지 않았다. README.md, docs/coding-task-run.md, docs/demo.md를 읽었다.

## 0. 준비와 원본 보존

01:31:27에 진행 중인 측정은 없었다. 기존 시범 서버의 PID 파일과 8090 리스너가 3908553으로 일치했고 busy=false였다. 01:31:36에 해당 프로세스만 종료했다. demo-server.log와 demo-server.pid를 각각 demo-server.old.log와 demo-server.old.pid로 이름을 바꿨다. 포트에 남은 리스너는 없었다.

Windows의 추적 파일 변경은 없었다. 미추적 .codex-attachments/와 ollama-install.sh는 그대로 두었다. Windows는 50c8080에서, 노트북은 0195c85에서 0f49770으로 빨리 감기했다. 노트북은 번들 HEAD를 FETCH_HEAD로 받아 experiments 경로의 커밋 간 변경이 없음을 확인한 뒤 --no-overwrite-ignore로 병합했다. sparse-checkout은 변경하지 않았다.

| 노트북 확인 항목 | 결과 |
|---|---|
| 병합 전 experiments 추적 파일 | 419개 |
| 병합 전 runs.jsonl | 169개 |
| 01:32:28 병합 후 SHA-256 | 419개 및 169개 모두 일치 |
| Git 추적 실험 파일 중 작업 폴더에 없는 파일 | 0개, 복원 없음 |
| 병합 전 해시 목록 | /tmp/olca-check.A9wJBY9q/tracked 및 runs |

노트북의 병합 전후 git status --short는 같았다.

```
 M experiments/reason-first/gemma2-2b/runs.jsonl
 M experiments/reason-first/llama3.2-3b/runs.jsonl
 M experiments/reason-first/qwen2.5-3b/runs.jsonl
 M experiments/reason-first/smoke2/runs.jsonl
?? demo-server.old.log
?? demo-server.old.pid
```

두 사본에서 coding-tasks, scripts/dev, scripts/knowledge, scripts/evidence, scripts/pet과 src/main/java/com/example/olca 아래 ai, chat, global, knowledge, session, tag, user, verification, coding/web 경로는 사라졌다. 해당 경로의 잔여 추적 파일과 미추적 파일은 모두 0개였다. 노트북에서 coding-evidence/는 경로 조회와 상태 목록에 나타나지 않았다. 별도 삭제는 하지 않았다.

## 1. 빌드와 시험

Gradle 01:32:37–01:37:11, BUILD SUCCESSFUL in 4m 33s. 실행 작업 5개. Python 시험과 과제 검사, 클래스패스 및 이미지 확인은 01:37:21–01:37:29에 진행했다.

| 시험 | 전체 | 건너뜀 | 실패 | 오류 |
|---|---:|---:|---:|---:|
| CodingRunCliTest | 8 | 0 | 0 | 0 |
| CodingRunnerTest | 37 | 1 | 0 | 0 |
| DemoServerTest | 3 | 0 | 0 | 0 |
| PythonCodingRunnerTest | 12 | 0 | 0 | 0 |
| ml/tests | 61 | 0 | 0 | 0 |

make-tasks.py --check 종료 코드 0. 클래스패스는 build/classes/java/main, build/resources/main, jackson-core-3.1.2.jar, jackson-databind-3.1.2.jar, jackson-annotations-2.21.jar였다.

Ollama 0.40.22 · http://192.168.0.6:11434

| 모델 | digest |
|---|---|
| qwen2.5:3b | 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b |
| gemma2:2b | 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7 |
| llama3.2:3b | a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72 |

## 2. 측정 실행과 기존 기록 대조

01:37:39–01:41:09. 새 출력 경로 experiments/cleanup-check. 실행 시 미커밋 변경 경고가 나왔다. git status의 추적 변경은 준비 단계와 같은 runs.jsonl 4개였다.

비교 기준은 reason-first의 동일 모델·과제, 시드 201, select3 실행이다. 상태와 판정 순서는 8회 모두 같았다. 마지막 세 열은 같은 순번끼리 일치한 수 / 대상 수다.

| 모델 | 과제 | status | outcomes 순서 | 응답 SHA-256 | 프롬프트 SHA-256 | 요청 옵션 |
|---|---|---|---|---:|---:|---:|
| qwen2.5:3b | java-count-distinct | PASS_FIRST_TRY | PASSED | 1/1 | 1/1 | 1/1 |
| qwen2.5:3b | java-evens-first | PASS_SELECTED | TESTS_FAILED, PASSED | 2/2 | 2/2 | 2/2 |
| qwen2.5:3b | java-rotate-left | RULE_VIOLATION | RULE_VIOLATION | 1/1 | 1/1 | 1/1 |
| qwen2.5:3b | python-count-distinct | PASS_SELECTED | FORMAT_ERROR, PASSED | 2/2 | 2/2 | 2/2 |
| gemma2:2b | java-count-distinct | PASS_SELECTED | COMPILE_ERROR, PASSED | 2/2 | 2/2 | 2/2 |
| gemma2:2b | java-evens-first | RULE_VIOLATION | TESTS_FAILED, TESTS_FAILED, RULE_VIOLATION | 3/3 | 3/3 | 3/3 |
| gemma2:2b | java-rotate-left | FAIL_AFTER_RETRY | TESTS_FAILED, TESTS_FAILED, TESTS_FAILED | 3/3 | 3/3 | 3/3 |
| gemma2:2b | python-count-distinct | PASS_SELECTED | TESTS_FAILED, PASSED | 2/2 | 2/2 | 2/2 |

- model-requests.json에서 temperature 0.8, seed는 요청 순서대로 201, 202, 203 중 실제 요청한 만큼, num_predict 1024였다.
- conditions.json에서 tasksDir은 coding-tasks-v2, policyVersion은 2였다. 두 옵션은 명령에 지정하지 않았다.
- result.json 8개에서 evidenceCount, evidenceFile, selfCheckFixLimit, selfCheckMode, effectiveSelfCheckMode, analysisCalls, reasoningFirst, publicExamplesShown은 모두 없었다.
- runs.jsonl 8줄 모두 evidence=false, selfCheck=select3이었다. ENV_UNVERIFIABLE 0회, RUN_ERROR 0회.
- summary.md 생성 확인. 예상 실행 8회 = 완료 8 + 제외 0 + 누락 0. 계획 밖 0회.

## 3. 기존 기록 재집계

01:41:26–01:41:27. 두 명령 모두 종료 코드 0. 옵션 변경 없음.

| Qwen 조건 | judged | firstTryPass | finalPass | 기존 summary.json과 대조 |
|---|---:|---:|---:|---|
| 후보 3개 | 150 | 75 | 119 | 같음 |
| 후보 3개 · 말로 먼저 | 150 | 90 | 125 | 같음 |

| 모델 | 흐름 | 최종 통과 평균 (시드별) | 기존 select-flow.md와 대조 |
|---|---|---|---|
| gemma2:2b | select3 | 32.0 (33, 30, 33) | 같음 |
| gemma2:2b | plan-select3 | 32.67 (32, 35, 31) | 같음 |
| llama3.2:3b | select3 | 29.0 (29, 32, 26) | 같음 |
| llama3.2:3b | plan-select3 | 24.67 (22, 24, 28) | 같음 |
| qwen2.5:3b | select3 | 39.67 (41, 39, 39) | 같음 |
| qwen2.5:3b | plan-select3 | 41.67 (44, 41, 40) | 같음 |

## 4. 시범 서버

01:41:41에 노트북에서 새 코드로 기동했다. PID 3938747. 진행 API의 busy가 false일 때만 다음 요청을 보냈다.

| 확인 | 결과 |
|---|---|
| GET / | HTTP 200, OLCA 코드 실행기 문구 있음 |
| GET /api/config 흐름 | select3, retry2 |
| 모델 | qwen2.5:3b, gemma2:2b, llama3.2:3b |
| seed / freshModel / runtime | 201 / true / docker |
| policyVersion / tasksDir | 2 / coding-tasks-v2 |
| GET /api/tasks | 50개, Java 25개, Python 25개 |
| java-count-distinct, qwen2.5:3b, ex-select3 요청 | HTTP 400 |

| 시각 | 모델 / 과제 / 흐름 | status | outcomes | 경과 | 비공개 이름 검출 | 응답 SHA-256 |
|---|---|---|---|---:|---:|---|
| 01:41:55–01:42:29 | qwen2.5:3b / java-evens-first / select3 | PASS_SELECTED | TESTS_FAILED, PASSED | 33.63초 | 0 | 1·2번째 모두 기존과 같음 |
| 01:42:29–01:43:16 | gemma2:2b / java-rotate-left / retry2 | FAIL_AFTER_RETRY | TESTS_FAILED, TESTS_FAILED, TESTS_FAILED | 46.81초 | 0 | 대조 대상 없음 |

경과는 POST 직전부터 busy=false 확인까지다. GET /api/runs/<runId>에서 비공개 사례 이름을 확인했다. lastError는 없었다. 01:43:16에 준비 단계 해시 목록 2개를 다시 확인했고 모두 일치했다. 01:43:26에 프로세스와 http://127.0.0.1:8090/ 응답 200을 확인했다. 서버는 실행 상태로 두었다.

## 판정 이미지와 기타 기록

olca-rerun-verifier:local의 ID가 두 차례 변경됐다. 별도 이미지 빌드 명령을 실행하지 않았다.

| 확인 시점 | 이미지 ID |
|---|---|
| 측정 전 | sha256:ce6a36deb7d2da0d053034c9d63e1fed08f684981f7a144b17ce83c783f614f4 |
| 측정 8회 후 | sha256:abc7961fb00672a2f391fac5ea5240b5cbf77165cf71e0f63aacf9c176805723 |
| 시범 2회 후 | sha256:e235cc2aafe0372791af32b6cafdd9a478673403dfae8b29da6c45956da851a6 |

실행하지 못한 지정 검사는 없었다. 측정 후 원격 끝이 fdcadcf로 변경되어 보고서 커밋 전 Windows에서만 빨리 감기했다. 노트북 실행 기준은 0f49770이다.

## 실행 명령과 종료 코드

아래 준비·시험·측정·집계·조회 명령은 모두 종료 코드 0이었다. 시범 서버 기동은 기동 셸의 종료 코드다. 거절 요청은 curl 종료 코드 0, HTTP 상태 400이었다. 명령은 저장소 루트 기준으로 적었다. Windows의 g는 git -c safe.directory=D:/Code/OLCA이며 $f는 임시 번들 경로다.

### 기존 서버와 Windows 준비

```
test "$(cat demo-server.pid)" = 3908553; test ! -e demo-server.old.pid; test ! -e demo-server.old.log; curl -fsS 'http://127.0.0.1:8090/api/progress?since=0' | /usr/bin/python3.12 -c 'import sys,json;b=json.load(sys.stdin)["busy"];print("busy",b);sys.exit(b is not False)'; kill $(cat demo-server.pid); date -Is; mv -n demo-server.log demo-server.old.log; mv -n demo-server.pid demo-server.old.pid; sleep 2; ls -l demo-server.old.*; ss -Hltnp 'sport = :8090'
g status --short
g branch --show-current
g diff --stat
g fetch origin claude/pensive-mendel-wqjv1v
g merge -q --ff-only 0f49770
g rev-parse HEAD
g bundle create $f HEAD ^0195c85
scp -i $key $f mycom@192.168.0.109:/tmp/olca-cleanup-0f49770-d93196ba7d1846dd91a535a4e225aaf9.bundle
```

### 노트북 병합 및 시험

```
export GIT_OPTIONAL_LOCKS=0; git fetch /tmp/olca-cleanup-0f49770-d93196ba7d1846dd91a535a4e225aaf9.bundle HEAD; git rev-parse HEAD FETCH_HEAD; test "$(git rev-parse FETCH_HEAD)" = 0f49770bf68df73353bdfebe8e56fc6d4cdd8127; git diff --exit-code --quiet HEAD FETCH_HEAD -- experiments; d=$(mktemp -d /tmp/olca-check.XXXXXXXX); echo "$d"; git status --short | tee "$d/status"; git ls-files -z -- experiments | xargs -0 -r sha256sum > "$d/tracked"; find experiments -type f -name runs.jsonl -print0 | sort -z | xargs -0 sha256sum > "$d/runs"; wc -l "$d/tracked" "$d/runs"; git merge -q --ff-only --no-overwrite-ignore FETCH_HEAD; git rev-parse HEAD; git ls-files -z -- experiments | /usr/bin/python3.12 -c 'import os,sys;print("missing",[os.fsdecode(p) for p in sys.stdin.buffer.read().split(b"\0") if p and not os.path.isfile(p)])'; sha256sum -c --quiet "$d/tracked"; find experiments -name runs.jsonl -type f -print0 | sort -z | xargs -0 sha256sum | cmp "$d/runs" -; echo hashes-ok; git status --short; for f in coding-tasks scripts/dev scripts/knowledge scripts/evidence scripts/pet src/main/java/com/example/olca/{ai,chat,global,knowledge,session,tag,user,verification,coding/web} src/test/resources/coding-evidence; do if test -e "$f"; then echo "exists $f"; fi; done; git ls-files -- coding-tasks scripts/dev scripts/knowledge scripts/evidence scripts/pet src/main/java/com/example/olca/{ai,chat,global,knowledge,session,tag,user,verification,coding/web} src/test/resources/coding-evidence; git ls-files --others -- coding-tasks scripts/dev scripts/knowledge scripts/evidence scripts/pet src; date -Is
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"; export PATH="$JAVA_HOME/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1; export VERIFY_IMAGE_NAME=olca-rerun-verifier:local
./gradlew --offline test
/usr/bin/python3.12 -m unittest discover -s ml/tests -p "test_*.py"
/usr/bin/python3.12 scripts/coding/make-tasks.py --check
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p'); test -n "$CP"
docker image inspect olca-rerun-verifier:local --format '{{.Id}}'
date -Is; curl -fsS http://192.168.0.6:11434/api/version; echo; curl -fsS http://192.168.0.6:11434/api/tags | /usr/bin/python3.12 -c 'import json,sys;print({m["name"]:m["digest"] for m in json.load(sys.stdin)["models"] if m["name"] in ("qwen2.5:3b","gemma2:2b","llama3.2:3b")})'
```

### 측정과 대조

```
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models qwen2.5:3b,gemma2:2b --flow select3 --tasks java-count-distinct,java-evens-first,java-rotate-left,python-count-distinct --temperature 0.8 --seeds 201 --fresh-model --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/cleanup-check | wc -l
docker image inspect olca-rerun-verifier:local --format '{{.Id}}'
/usr/bin/python3.12 -c 'from pathlib import Path as P
import hashlib,json
def read(f): return json.loads(f.read_text())
def rows(p): return list(map(json.loads,(p/"runs.jsonl").read_text().splitlines()))
def opts(p): return [tuple(a["options"].get(k,"absent") for k in ("temperature","seed","num_predict")) for a in read(p/"model-requests.json")["requests"]]
def compare(f,g):
    if not f.is_file(): return "old missing"
    if not g.is_file(): return "new missing"
    return hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256(g.read_bytes()).digest()
root=P("experiments/cleanup-check")
c=read(root/"conditions.json")
print(c.get("tasksDir"),c.get("policyVersion"),len(rows(root)))
keys="evidenceCount evidenceFile selfCheckFixLimit selfCheckMode effectiveSelfCheckMode analysisCalls reasoningFirst publicExamplesShown".split()
for r in rows(root):
    old=P("experiments/reason-first",r["model"].replace(":","-"))
    m,=[x for x in rows(old) if x["model"]==r["model"] and x["taskId"]==r["taskId"] and x["seed"]==201 and x["selfCheck"]=="select3"]
    a,b=old/"coding-runs"/m["runId"],root/"coding-runs"/r["runId"]
    print(r["model"],r["taskId"],r["status"],r["outcomes"],(r["status"],r["outcomes"])==(m["status"],m["outcomes"]),r.get("evidence"),r.get("selfCheck"),set(keys)&read(b/"result.json").keys())
    print([[compare(a/f,b/f) for f in (P("attempt-"+str(i),name) for name in ["raw-response.txt","prompt.txt"])] for i in range(1,max(len(m["outcomes"]),len(r["outcomes"]))+1)],opts(a)==opts(b),opts(b))
    if opts(a)!=opts(b):print("prior",opts(a))
print((root/"summary.md").read_text()[:370])'
grep -m 2 '예상 실행' experiments/cleanup-check/summary.md
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --summarize-only --out experiments/reason-first/qwen2.5-3b --summary-out /tmp/olca-resum-qwen | wc -l
/usr/bin/python3.12 ml/run.py analysis.select_flow_report --runs experiments/reason-first/qwen2.5-3b experiments/reason-first/gemma2-2b experiments/reason-first/llama3.2-3b --out /tmp/olca-resum-flow | wc -l
/usr/bin/python3.12 -c 'import json,pathlib
P=pathlib.Path
def counts(p):
    return [(c["model"],*[c["all"][k] for k in ("judged","firstTryPass","finalPass")]) for c in json.loads(P(p).read_text())["conditions"]]
def flows(p):
    return [tuple(x.strip() for x in (a[1],a[2],a[5])) for line in P(p).read_text().split("## 흐름별")[1].split("## ")[0].splitlines() if line.startswith("| ") and (a:=line.split("|"))[2].strip() in ("select3","plan-select3")]
for fn,a,b in [(counts,"experiments/reason-first/qwen2.5-3b/summary.json","/tmp/olca-resum-qwen/summary.json"),(flows,"experiments/reason-first/report/select-flow.md","/tmp/olca-resum-flow/select-flow.md")]:
    print(fn(a),fn(a)==fn(b))
    if fn(a)!=fn(b):print(fn(b))'
```

### 시범 실행과 최종 확인

```
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p'); test -n "$CP"; ss -ltn 'sport = :8090'; test -z "$(ss -Hltn 'sport = :8090')"; test ! -e demo-server.log; test ! -e demo-server.pid; date -Is; nohup java -cp "$CP" com.example.olca.coding.demo.DemoServer --ollama-url http://192.168.0.6:11434 --host 0.0.0.0 --port 8090 > demo-server.log 2>&1 < /dev/null & echo $! > demo-server.pid; sleep 3; cat demo-server.pid; head -5 demo-server.log; kill -0 $(cat demo-server.pid)
curl -fsS -w '%{http_code}' http://127.0.0.1:8090/ | /usr/bin/python3.12 -c 'import sys;s=sys.stdin.read();print(s[-3:],"OLCA 코드 실행기" in s[:-3])'; curl -fsS http://127.0.0.1:8090/api/config | /usr/bin/python3.12 -c 'import json,sys;c=json.load(sys.stdin);c["flows"]=[f["id"] for f in c["flows"]];print(c)'; curl -fsS http://127.0.0.1:8090/api/tasks | /usr/bin/python3.12 -c 'import json,sys,collections;t=json.load(sys.stdin);print(len(t),collections.Counter(x["language"] for x in t))'; curl -fsS 'http://127.0.0.1:8090/api/progress?since=0' | /usr/bin/python3.12 -c 'import json,sys;p=json.load(sys.stdin);print(p["busy"],bool(p["lastError"]))'
curl -sS -o /dev/null -w '%{http_code}\n' -H 'Content-Type: application/json' -d '{"taskId":"java-count-distinct","model":"qwen2.5:3b","flow":"ex-select3"}' http://127.0.0.1:8090/api/runs
/usr/bin/python3.12 -u -c 'import subprocess as sp,json,hashlib,time,datetime as dt
from pathlib import Path
def api(path,*args):
    return sp.check_output(["curl","-fsS",*args,"http://127.0.0.1:8090/api/"+path])
def progress():
    s=json.loads(api("progress?since=0"))
    if s.get("lastError"): raise SystemExit("lastError")
    return s
def stamp():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")
for model,task,flow in [("qwen2.5:3b","java-evens-first","select3"),("gemma2:2b","java-rotate-left","retry2")]:
    if progress()["busy"]: raise SystemExit("busy")
    old=Path("experiments/reason-first",model.replace(":","-"))
    matches=[] if flow=="retry2" else [r for r in map(json.loads,(old/"runs.jsonl").read_text().splitlines()) if r["model"]==model and r["seed"]==201 and r["selfCheck"]=="select3" and r["taskId"]==task]
    print(stamp(),model,task,"matches",len(matches))
    start=time.monotonic()
    api("runs","-H","Content-Type: application/json","-d",json.dumps(dict(taskId=task,model=model,flow=flow)))
    prev=None
    while True:
        p=progress()
        if prev!=p["latestSeq"]:
            prev=p["latestSeq"]
            print(stamp(),"busy",p["busy"],"seq",prev,"logBytes",Path("demo-server.log").stat().st_size)
        if not p["busy"]: break
        time.sleep(1)
    elapsed=round(time.monotonic()-start,2)
    rid=p["current"]["runId"]
    raw=api("runs/"+rid).decode()
    r=json.loads(raw)
    outcomes=[a.get("outcome") for a in r["attempts"]]
    print(stamp(),rid,r["status"],outcomes,elapsed,r.get("startedAt"),r.get("finishedAt"))
    if r["status"]=="ENV_UNVERIFIABLE": raise SystemExit("ENV_UNVERIFIABLE")
    names=[cols[0] for line in Path("coding-tasks-v2",task,"cases.tsv").read_text().splitlines() if line and not line.startswith("#") and (cols:=line.split("\t"))[1]!="public"]
    print("nonpublic hits",sum(n in raw or n in json.dumps(r,ensure_ascii=False) for n in names))
    if flow=="retry2":continue
    print("prior",[(m["status"],m["outcomes"]) for m in matches])
    for i in range(1,len(outcomes)+1):
        f=Path("attempt-"+str(i),"raw-response.txt")
        orig=old/"coding-runs"/matches[0]["runId"]/f if matches else None
        demo=Path("demo-runs",rid,f)
        print(i,"orig missing" if not orig or not orig.is_file() else "demo missing" if not demo.is_file() else hashlib.sha256(orig.read_bytes()).digest()==hashlib.sha256(demo.read_bytes()).digest())
print(stamp(),"done")'
docker image inspect olca-rerun-verifier:local --format '{{.Id}}'
sha256sum -c --quiet /tmp/olca-check.A9wJBY9q/tracked
sha256sum -c --quiet /tmp/olca-check.A9wJBY9q/runs
kill -0 $(cat demo-server.pid)
curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8090/
```

### 측정 이후 Windows 동기화

```
g fetch origin claude/pensive-mendel-wqjv1v
g merge-base --is-ancestor HEAD FETCH_HEAD
g merge --ff-only --no-overwrite-ignore fdcadcf
```

## Claude의 해석

위 내용은 Codex가 실행해 보고한 것이고, 내가 직접 본 것은 이 보고서뿐이다. 노트북의 `experiments/cleanup-check`, `demo-runs`, `demo-server.log`, 원본 `coding-runs`는 보지 못했다. 보고서 머리의 날짜는 2026-12-16 KST로 적혀 있고 파일 이름은 내가 프롬프트에서 정한 2026-12-15다.

- **정리 뒤에도 모델에 보내는 요청과 받는 응답이 측정 때와 같다.** 8회 실행에서 답 16개의 프롬프트 SHA-256, 응답 원문 SHA-256, 요청 옵션이 `experiments/reason-first/<모델 폴더>`(select3, 시드 201)의 원본과 모두 같고, 상태와 판정 순서도 같다(위 "2. 측정 실행과 기존 기록 대조" 표). 코드를 지우면서 측정 경로를 건드리지 않았다는 것을 실제 Ollama·Docker에서 확인한 것이다. 내 세션에서는 프롬프트 글의 해시만 비교했었다.
- **바꾼 기본값이 맞게 잡혔다.** 과제 폴더와 정책 판을 주지 않았는데 `coding-tasks-v2`, `2`로 기록됐다(같은 절).
- **지운 기록 항목은 새 결과에 없고, 남긴 항목은 예전 형식 그대로다**(`evidence=false`, `selfCheck=select3`).
- **저장된 기록을 다시 집계한 숫자가 그대로다.** qwen2.5:3b의 판정·첫 통과·최종 통과 수와 세 모델의 흐름별 시드 평균이 기존 `summary.json`, `report/select-flow.md`와 같다(위 "3. 기존 기록 재집계" 표). 내 세션에서 본 것(37개 폴더가 글자 단위로 같음)은 저장소 사본 기준이었고, 이번 것은 노트북 원본 기준이다.
- **오프라인 빌드가 노트북에서 됐다.** 고정한 의존성 버전이 노트북 캐시에 있었다. 시험 수는 내가 돌린 것과 같다(8 / 37 건너뜀 1 / 3 / 12, Python 61).
- **시범 서버는 새 코드로 두 방식 모두 돌았다.** `select3`는 응답 원문이 측정 기록과 같다. `retry2`는 실제 환경에서 처음 돌았고 견줄 기록은 없다(온도 0). `ex-select3`는 400으로 거절됐다.
- **병합에서 사라진 파일은 없었다**(419개, 169개 해시 일치). 지난번과 달리 방법을 프롬프트에 적어 둔 결과다.

### 판정 이미지 ID가 두 번 바뀐 것 (원인 미확인)

Codex가 빌드 명령을 따로 돌리지 않았는데 `olca-rerun-verifier:local`의 ID가 측정 뒤와 시범 뒤에 각각 달라졌다. 저장소 코드로 확인되는 것은 여기까지다.

- `scripts/coding/judge-attempt.sh`의 `image` 단계가 실행 묶음을 시작할 때마다 `docker build`를 돌린다. 즉 빌드 자체는 평소에도 일어나며 이번에 생긴 동작이 아니다.
- `scripts/coding/judge.Dockerfile`은 저장소 파일을 복사하지 않고 `apt-get install`만 한다. 캐시가 맞으면 같은 ID가 나와야 한다.

첫 번째 변경은 이번 정리에서 Dockerfile을 옮기며 내용이 달라진 것(파일 위치, 마지막 `CMD`)으로 설명될 수 있지만, 두 번째 변경은 그 사이 코드가 바뀌지 않았으므로 그것으로 설명되지 않는다. 빌드 캐시가 쓰이지 않아 패키지 설치가 다시 돈 것인지는 보고서로 알 수 없다. 원인은 미확인으로 둔다.

이번 10회 실행의 판정 결과는 기록과 같았으므로 이 변화가 결과를 바꿨다는 근거는 없다. 다만 설치가 매번 다시 돈다면 실행마다 판정 환경(패키지 버전)이 달라질 수 있고 인터넷이 끊기면 빌드가 실패한다. 이전 측정들에서도 같은 일이 있었는지는 실행 폴더의 `image-id.txt`를 견줘 보면 알 수 있는데, 아직 보지 않았다.

확인되지 않은 것: 이미지 ID가 바뀐 원인과 이전 측정에서의 이미지 ID, 실제 브라우저에서 사람이 눌렀을 때의 화면(Codex는 API로만 실행했다), `fdcadcf`의 `demo.sh`를 노트북에서 돌린 결과(노트북은 `0f49770`에 있다), llama3.2:3b의 실제 실행.
