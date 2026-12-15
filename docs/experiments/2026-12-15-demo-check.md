# OLCA 시범 화면 확인

2026-12-15 KST · claude/pensive-mendel-wqjv1v · 0195c857c92676dc0a8ade2eb594bcb3f7abf3db

노트북 로컬 화면은 HTTP 200이었다. Windows에서 노트북 주소로 접속한 결과는 시간 초과였다. 실제 실행 4회는 노트북 로컬 API로 진행했다. 사용자의 이번 실행 지시에 따라 개발자 모니터 없이 진행했고 codex/dev-monitor를 사용하지 않았다.

## 환경과 준비

- Windows D:\Code\OLCA, 노트북 /home/mycom/work/olca-rerun-h3WWDymx/code (detached HEAD)
- Ollama 0.40.22 · http://192.168.0.6:11434 · olca-rerun-verifier:local
- 준비 시작 18:40:18. 실행 중인 측정은 없었다. Windows에서 추적 파일 변경은 없었다. 두 사본의 HEAD가 기준 커밋과 일치했다.
- docs/demo.md를 읽었다. 준비 시 8090 포트에 리스너가 없었다.

| 모델 | digest |
|---|---|
| qwen2.5:3b | 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b |
| gemma2:2b | 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7 |
| llama3.2:3b | a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72 |

## 병합과 원본 복원

노트북에서 병합 명령에만 sparse-checkout을 적용했다. 기존 reason-first 30개와 새로 추적될 public-examples 26개를 제외 패턴으로 지정했다. 빨리 감기 후 reason-first에서 Git과 내용이 달랐던 runs.jsonl 4개는 남았고 Git과 동일했던 집계 파일 26개가 작업 폴더에서 사라졌다. 병합 후 sha256sum은 종료 코드 1이었다. 이때 진행을 중단했다.

복원 전 19:27:19에 git sparse-checkout list는 종료 코드 128과 함께 다음을 출력했다.

```
fatal: this worktree is not sparse
```

누락 경로별로 HEAD의 파일과 병합 전 SHA-256이 같은지 먼저 확인했다. 기존 파일에 쓰지 않고 git show로 26개만 복원했다. 복원 시 색인과 설정은 변경하지 않았다.

| 확인 | 결과 |
|---|---|
| 복원 완료 시각 | 19:27:31 |
| reason-first 복원 파일 | 26/26 SHA-256 일치 |
| reason-first 전체 대조 대상 | 30/30 일치 |
| experiments 아래 runs.jsonl | 169/169 일치 |
| public-examples | 26/26 일치 |
| experiments 아래 추가 누락 추적 파일 | 0 |
| skip-worktree | 복원 전후 52개 |
| .git/index SHA-256 전후 | 4c79fae1d5a2fa1d3fb3fbd57b043b32b9e12462f94473c1c4539f3521f3f194 |
| git status --short | 복원 전후 동일한 4줄 |

```
 M experiments/reason-first/gemma2-2b/runs.jsonl
 M experiments/reason-first/llama3.2-3b/runs.jsonl
 M experiments/reason-first/qwen2.5-3b/runs.jsonl
 M experiments/reason-first/smoke2/runs.jsonl
```

## Gradle 시험

19:33:44–19:42:29 · BUILD SUCCESSFUL in 8m 44s · 종료 코드 0. Gradle 10과 호환되지 않는 사용 중단 예정 기능 경고가 출력됐다.

| 클래스 | 시험 | 건너뜀 | 실패 | 오류 |
|---|---:|---:|---:|---:|
| CodingRunCliTest | 15 | 0 | 0 | 0 |
| CodingRunnerTest | 51 | 1 | 0 | 0 |
| DemoServerTest | 3 | 0 | 0 | 0 |
| PythonCodingRunnerTest | 12 | 0 | 0 | 0 |

## 서버 확인

19:42:45에 8090 포트가 비어 있음을 재확인하고 nohup으로 시작했다. PID 3908553. 19:42:54부터 API를 확인했다.

| 항목 | 결과 |
|---|---|
| a. 노트북 GET / | HTTP 200, OLCA 코드 실행기 문구 있음 |
| b. models | qwen2.5:3b, gemma2:2b, llama3.2:3b |
| flows ID | select3, ex-select3, retry2 |
| seed / freshModel / runtime | 201 / true / docker |
| policyVersion / tasksDir | 2 / coding-tasks-v2 |
| c. GET /api/tasks | 50개, Java 25개, Python 25개 |
| d. Windows GET http://192.168.0.109:8090/ | HTTP 응답 없음, curl 000, 21,037 ms 후 시간 초과 |
| 방화벽 | 19:43:27 sudo 인증 필요로 상태 미확인, 설정 변경 없음 |

```
curl: (28) Failed to connect to 192.168.0.109:8090 after 21037 ms: Could not connect to server
sudo: 암호가 필요합니다
```

## 실제 실행

select3, 시드 201. POST 직전부터 진행 조회에서 busy=false를 확인할 때까지의 경과 시간이다. 대조 대상은 experiments/reason-first의 같은 모델·과제·흐름·시드 기록이다. SHA-256은 같은 순번의 raw-response.txt를 비교했다. 비공개 이름은 GET /api/runs/<runId> 응답에서 검출된 비공개 사례 이름 수다.

| 시작–종료 | 모델 / 과제 | status | attempts[].outcome 순서 | 경과 | 기존 상태·판정 일치 | SHA-256 순서 | 비공개 이름 |
|---|---|---|---|---:|---|---|---:|
| 19:43:36–19:43:57 | qwen2.5:3b / java-count-distinct | PASS_FIRST_TRY | PASSED | 21.46초 | 같음 | 같음 | 0 |
| 19:43:57–19:44:25 | qwen2.5:3b / java-evens-first | PASS_SELECTED | TESTS_FAILED, PASSED | 27.52초 | 같음 | 같음, 같음 | 0 |
| 19:44:25–19:44:40 | qwen2.5:3b / java-rotate-left | RULE_VIOLATION | RULE_VIOLATION | 15.30초 | 같음 | 같음 | 0 |
| 19:44:40–19:45:22 | gemma2:2b / java-rotate-left | FAIL_AFTER_RETRY | TESTS_FAILED, TESTS_FAILED, TESTS_FAILED | 41.71초 | 같음 | 같음, 같음, 같음 | 0 |

진행 API의 완료 시점 latestSeq는 순서대로 9, 26, 34, 59였다. ENV_UNVERIFIABLE 및 lastError는 없었다. 19:45:30에 busy=false, lastError=null, 로그 1줄 49바이트, 프로세스 실행 중을 확인했다. 서버는 종료하지 않았다. Windows 브라우저 표시와 방화벽 상태는 확인하지 못했다.

## 실행 명령과 종료 코드

Windows 준비 명령은 모두 0이었다. 아래에서 g는 git -c safe.directory=D:/Code/OLCA를 뜻한다. 번들은 Windows 임시 폴더에서 전송했다.

```
g status --short
g branch --show-current
g diff --stat
g fetch origin claude/pensive-mendel-wqjv1v
g merge --ff-only 0195c85
g rev-parse HEAD
g bundle create $f HEAD ^a23f581
scp -i $key $f "${target}:/tmp/$bundle"
```

노트북 번들 fetch와 merge는 0, 병합 직후 해시 조회는 1이었다. 복원 전후 상태 조회와 복원·대조는 위 list 예외 외에 0이었다. 아래는 저장소 루트 기준이며 $f는 복원 대상에서 누락과 해시 일치를 확인한 개별 경로다.

```
git fetch /tmp/olca-demo-0195c85-02f958af4b5649beac37557564340dfc.bundle HEAD
git -c core.sparseCheckout=true -c core.sparseCheckoutCone=false merge -q --ff-only --no-overwrite-ignore FETCH_HEAD
git rev-parse HEAD
d=/tmp/olca-demo-preserve.SO39OrZR
sha256sum $(cat "$d/paths") > "$d/after"
git sparse-checkout list
git ls-files -v | grep -c '^S'
git status --short | wc -l
git status --short
sha256sum .git/index
set -C
test ! -e "$f"
test ! -L "$f"
mkdir -p -- "$(dirname "$f")"
git show "HEAD:$f" > "$f"
sha256sum -c "$d/before"
sha256sum -c --quiet "$d/runs-before"
find experiments -name runs.jsonl -type f -print0 | sort -z | xargs -0 sha256sum | cmp "$d/runs-before" -
git ls-files -z -- experiments | /usr/bin/python3.12 -B -c 'import sys,os; missing=[p for p in sys.stdin.buffer.read().split(b"\0") if p and not os.path.lexists(p)];print("missing",len(missing));[print(os.fsdecode(p)) for p in missing]'
```

노트북 시험, 기동 셸과 로컬 확인 명령은 0이었다. 백그라운드 서버는 실행 중이다.

```
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"; export PATH="$JAVA_HOME/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
export VERIFY_IMAGE_NAME=olca-rerun-verifier:local
./gradlew --offline test --tests '*CodingRun*' --tests '*DemoServerTest*'
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p'); test -n "$CP"; ss -ltn 'sport = :8090'; test -z "$(ss -Hltn 'sport = :8090')"; test ! -e demo-server.log; test ! -e demo-server.pid; date -Is; nohup java -cp "$CP" com.example.olca.coding.demo.DemoServer --ollama-url http://192.168.0.6:11434 --host 0.0.0.0 --port 8090 > demo-server.log 2>&1 < /dev/null & echo $! > demo-server.pid; sleep 3; cat demo-server.pid; head -5 demo-server.log; kill -0 $(cat demo-server.pid)
date -Is; curl -fsS http://192.168.0.6:11434/api/version; echo; curl -fsS http://192.168.0.6:11434/api/tags | /usr/bin/python3.12 -c 'import json,sys;print({m["name"]:m["digest"] for m in json.load(sys.stdin)["models"] if m["name"] in ("qwen2.5:3b","gemma2:2b","llama3.2:3b")})'; curl -fsS -w '%{http_code}' http://127.0.0.1:8090/ | /usr/bin/python3.12 -c 'import sys;s=sys.stdin.read();print(s[-3:],"OLCA 코드 실행기" in s[:-3])'; curl -fsS http://127.0.0.1:8090/api/config | /usr/bin/python3.12 -c 'import json,sys;c=json.load(sys.stdin);c["flows"]=[f["id"] for f in c["flows"]];print(c)'; curl -fsS http://127.0.0.1:8090/api/tasks | /usr/bin/python3.12 -c 'import json,sys,collections;t=json.load(sys.stdin);print(len(t),collections.Counter(x["language"] for x in t))'; curl -fsS 'http://127.0.0.1:8090/api/progress?since=0' | /usr/bin/python3.12 -c 'import json,sys;p=json.load(sys.stdin);print(p["busy"],bool(p["lastError"]))'
```

Windows curl은 28, 노트북 방화벽 조회는 1이었다.

```
curl.exe -sS -o NUL -w "%{http_code}" http://192.168.0.109:8090/
sudo -n ufw status verbose
```

노트북 실행·대조 명령은 0이었다. 각 curl 요청은 성공했다.

```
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
for model,task in [("qwen2.5:3b","java-count-distinct"),("qwen2.5:3b","java-evens-first"),("qwen2.5:3b","java-rotate-left"),("gemma2:2b","java-rotate-left")]:
    if progress()["busy"]: raise SystemExit("busy")
    old=Path("experiments/reason-first",model.replace(":","-"))
    matches=[r for r in map(json.loads,(old/"runs.jsonl").read_text().splitlines()) if r["model"]==model and r["seed"]==201 and r["selfCheck"]=="select3" and r["taskId"]==task]
    print(stamp(),model,task,"matches",len(matches))
    start=time.monotonic()
    api("runs","-H","Content-Type: application/json","-d",json.dumps(dict(taskId=task,model=model,flow="select3")))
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
    print("prior",[(m["status"],m["outcomes"]) for m in matches])
    for i in range(1,len(outcomes)+1):
        f=Path("attempt-"+str(i),"raw-response.txt")
        orig=old/"coding-runs"/matches[0]["runId"]/f if matches else None
        demo=Path("demo-runs",rid,f)
        print(i,"orig missing" if not orig or not orig.is_file() else "demo missing" if not demo.is_file() else hashlib.sha256(orig.read_bytes()).digest()==hashlib.sha256(demo.read_bytes()).digest())
print(stamp(),"done")'
```

최종 프로세스 및 로그 확인도 0이었다.

```
kill -0 "$(cat demo-server.pid)"
wc -cl demo-server.log
curl -fsS 'http://127.0.0.1:8090/api/progress?since=0' | /usr/bin/python3.12 -c 'import json,sys;p=json.load(sys.stdin);print(p["busy"],p["lastError"] is None,p["latestSeq"])'
```

## Claude의 해석

위 내용은 Codex가 실행해 보고한 것이고, 내가 직접 본 것은 이 보고서뿐이다. 노트북의 `demo-runs`, `demo-server.log`, 원본 `coding-runs`는 보지 못했다.

- **화면 서버는 실제 Ollama와 Docker에서 측정 도구와 같은 결과를 냈다.** 네 실행 모두 상태와 판정 순서가 `experiments/reason-first/<모델 폴더>/runs.jsonl`(select3, 시드 201)의 기록과 같고, 답 7개의 응답 원문 SHA-256도 모두 같다(위 "실제 실행" 표). 화면에서 누른 실행이 측정 때와 같은 요청을 보낸다는 뜻이다. 이 화면이 실제 환경에서 돈 것은 이번이 처음이다.
- **숨긴 사례 이름은 실행 결과 응답에 없었다**(네 실행 모두 0, 같은 표).
- **시험은 내가 돌린 것과 같은 수로 통과했다**(3 / 15 / 51 건너뜀 1 / 12, 위 "Gradle 시험" 표).
- **Windows에서는 화면이 열리지 않았다**(위 "서버 확인" 표 d, 21초 뒤 시간 초과). 서버는 노트북 안에서 200을 냈으므로 서버 문제가 아니라 노트북으로 들어오는 8090 연결이 막힌 것으로 보이지만, 방화벽 상태는 sudo 암호가 필요해 확인되지 않았다. 원인은 미확인으로 둔다. 영상은 노트북 브라우저에서 `http://127.0.0.1:8090/`으로 찍으면 이 문제와 무관하다.
- **병합 때 사라진 파일 26개는 내 프롬프트가 원인을 만들었다.** "지난번과 같은 방법으로 병합"이라고만 쓰고 방법을 지정하지 않았다. 26개는 Git 내용과 같았고 `git show`로 되살려 SHA-256이 모두 일치했으므로 잃은 것은 없다. `git status`의 4줄은 노트북의 측정 원본 `runs.jsonl`이 저장소 사본(답안 줄 인용을 가린 것)과 다르기 때문이며, 이번에 생긴 것이 아니다.
- 화면 코드에서 고칠 것은 보고되지 않았다. 코드 변경은 하지 않았다.

확인되지 않은 것: Windows 브라우저에서의 표시, 노트북 방화벽 상태, 실제 브라우저에서 사람이 눌렀을 때의 화면(Codex는 API로만 실행했다), `ex-select3`와 `retry2` 흐름의 실제 실행, Python 과제의 실제 실행.
