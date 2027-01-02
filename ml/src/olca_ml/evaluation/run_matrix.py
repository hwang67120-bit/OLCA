#!/usr/bin/env python3
"""과제 × 모델 × 시드 × 흐름으로 코딩 과제를 돌리고 통과율 표를 만든다. 표준 라이브러리만 쓴다.

  python3 ml/run.py evaluation.run_matrix --models qwen2.5:3b --flow retry2,select3 --temperature 0.8 \
      --seeds 201,211,221 --fresh-model --out experiments/<새 폴더>
  python3 ml/run.py evaluation.run_matrix --summarize-only --out experiments/<폴더> --summary-out <다른 폴더>

실행 하나는 명령줄 실행기(CodingRunCli)를 한 번 부르는 것이다. 결과는 <out>/runs.jsonl에 한 줄씩 쌓이고,
끝나면 <out>/summary.md와 summary.json을 쓴다.

- 첫 답만 평가(first), 재시도(off는 1번, retryN은 N번), 후보 선택(selectK).
- 집계는 저장된 측정 기록도 읽는다. 그 기록에는 지금은 돌릴 수 없는 조건(근거 있음, 자체 검증, 풀이 먼저, 예시 먼저)이
  들어 있어서, 그 이름과 짝 비교를 읽는 코드는 남아 있다. 기록의 "selfCheck" 항목이 흐름 이름이고 "evidence"는 근거 유무다.
- 중간에 멈춰도 같은 명령을 다시 돌리면 이미 끝난 조건은 건너뛴다.
- "환경 문제로 검증 불가"는 모델의 성적이 아니므로 통과율의 분모에서 빼고, 다시 돌릴 때 재시도한다.
- 규칙 위반은 분모에 넣되 둘로 나눠 센다. 형식 위반(응답 모양 때문에 답안이 실행되지 못함)과
  연산 제한 위반(허용되지 않은 연산을 씀)이다. 형식 위반을 뺀 "실행된 답안 중 통과"도 함께 낸다.
- 반복은 --seeds로 한다. 시드는 모델 요청의 options.seed로 나간다. 실제로 나간 값은 실행 폴더의
  model-requests.json에서 다시 읽어 기록한다. 온도 0에서는 시드를 바꿔도 응답이 같다.
- 시작할 때 커밋, 모델 digest, 시드, Ollama 버전을 <out>/conditions.json에 적는다. 같은 폴더에 이어서 돌릴 때 이 값이
  달라졌으면 멈춘다. 짝 비교의 양쪽이 같은 조건에서 나오게 하기 위해서다.
- 요청한 모델·과제·시드·흐름 조합을 예상 실행 목록(plan)으로 conditions.json에 남긴다. 과제나 흐름을 바꿔 이어 돌리면
  목록에 더해진다. 집계는 이 목록과 기록을 대조해 완료·제외·누락·중복·계획 밖을 따로 센다.
- 이미 끝난 실험 폴더를 다시 집계할 때는 --summarize-only --summary-out <다른 폴더>로 원본을 덮어쓰지 않는다.
"""
from olca_ml.paths import DEFAULT_TASKS_DIR, REPO_ROOT
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path
from olca_ml.domain.status import PASS_STATUSES
from olca_ml.domain.status import violation_kind  # noqa: F401  (이 모듈의 이름으로도 쓰인다)

ROOT = REPO_ROOT
CELL = {"PASS_FIRST_TRY": "1차 통과", "PASS_AFTER_FIX": "수정 후 통과", "PASS_SELECTED": "후보 선택 후 통과", "FAIL_AFTER_RETRY": "실패",
        "RULE_VIOLATION": "규칙 위반", "format": "형식 위반", "operation": "연산 제한 위반", "ENV_UNVERIFIABLE": "환경 문제", "RUN_ERROR": "실행 오류"}


def parse_arguments():
    parser = argparse.ArgumentParser(description="코딩 과제 실험 실행과 집계")
    parser.add_argument("--dev-events", action="store_true", help="LIVE 모니터 전용 응답 스트리밍")
    parser.add_argument("--out", required=True, help="결과 폴더 (예: experiments/first)")
    parser.add_argument("--models", default="", help="쉼표로 구분한 Ollama 모델 이름")
    parser.add_argument("--memory", choices=("off", "on", "both"), default="off",
                        help="코딩 기억 검색. both는 같은 과제와 시드에서 끈 뒤 켜서 비교한다")
    parser.add_argument("--tasks", default="", help="쉼표로 구분한 과제 id. 비우면 전체")
    parser.add_argument("--flow", "--self-check", dest="self_check", default="off",
                        help="흐름을 쉼표로 구분해 적는다: first(첫 답만), off(실패 내용을 주고 1번 다시 받음), retry3(다시 받는 횟수를 3으로. 숫자는 바꿀 수 있다), "
                             "select3(같은 첫 요청으로 후보 3개까지 받아 공개 사례를 통과한 첫 답을 냄. 고치지 않음. 0보다 큰 --temperature 필요). "
                             "예: retry2,select3 (기본 off)")
    parser.add_argument("--fresh-model", action="store_true",
                        help="모델 요청마다 모델을 내렸다가 다시 올린다. 직전 요청에 따라 응답이 달라지는 영향을 없앤다")
    parser.add_argument("--temperature", type=float, default=0.0,
                        help="모델 요청의 온도 (기본 0). 0에서는 시드를 바꿔도 응답이 같다. 조건 비교 실험은 0으로 두고, "
                             "서로 다른 답안을 모을 때만 올린다")
    parser.add_argument("--seeds", default="42", help="쉼표로 구분한 서로 다른 정수 시드 (기본 42)")
    parser.add_argument("--runtime", choices=("docker", "local"), default="docker",
                        help="판정 환경. local은 격리되지 않는 개발용이라 결과를 근거로 쓰면 안 된다")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"))
    parser.add_argument("--tasks-dir", default=str(DEFAULT_TASKS_DIR))
    parser.add_argument("--classpath", default="", help="비우면 gradle에서 얻는다")
    parser.add_argument("--run-timeout", type=int, default=1800, help="실행 하나의 제한 시간(초)")
    parser.add_argument("--policy-version", choices=("1", "2"), default="2",
                        help="허용 연산 정책의 판 (기본 2). 1은 Python 답안의 raise(내장 예외)를 막는다")
    parser.add_argument("--summarize-only", action="store_true", help="새로 돌리지 않고 runs.jsonl만 집계")
    parser.add_argument("--summary-out", default="",
                        help="--summarize-only와 함께: 집계 결과를 쓸 다른 폴더. 주면 --out 폴더는 읽기만 한다(기존 summary를 덮어쓰지 않음)")
    return parser.parse_args()


def classpath():
    wrapper = str(ROOT / ("gradlew.bat" if os.name == "nt" else "gradlew"))
    done = subprocess.run([wrapper, "-q", "codingClasspath"], cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    for line in done.stdout.splitlines():
        if line.startswith("CODING_CLASSPATH="):
            return line[len("CODING_CLASSPATH="):]
    sys.exit("gradle에서 클래스패스를 얻지 못했습니다:\n" + done.stdout + done.stderr)


def task_digests(tasks_dir, tasks):
    """과제 폴더 내용의 SHA-256. 같은 과제 id라도 사례가 다른 버전이면 값이 달라진다."""
    digests = {}
    for task in tasks:
        digest = hashlib.sha256()
        for path in sorted(p for p in (Path(tasks_dir) / task).rglob("*") if p.is_file()):
            digest.update(path.relative_to(Path(tasks_dir) / task).as_posix().encode("utf-8") + b"\0")
            digest.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
        digests[task] = digest.hexdigest()
    return digests


def task_ids(tasks_dir, chosen):
    available = sorted(path.name for path in Path(tasks_dir).iterdir() if (path / "task.properties").is_file())
    if not chosen:
        return available
    wanted = [task.strip() for task in chosen.split(",") if task.strip()]
    unknown = [task for task in wanted if task not in available]
    if unknown:
        sys.exit("없는 과제입니다: " + ", ".join(unknown))
    return wanted


SELF_CHECK_MODES = ("basic", "guided", "diagnose")
SELF_CHECK_MARK = {"basic": " · 자체 검증", "guided": " · 자체 검증+방향", "diagnose": " · 자체 검증+방향+원인"}


def mode_of(run):
    """기록에 남은 자체 검증 방식. 꺼져 있으면 None. 방식을 나누기 전의 기록(true)은 basic이다."""
    value = run.get("selfCheck")
    return None if not value else "basic" if value is True else value


def plan_of(mode):
    """"plan", "plan-retry2", "plan-select3"처럼 코드 앞에 풀이를 말로 먼저 쓰게 하는 조건인지."""
    return str(mode or "") == "plan" or str(mode or "").startswith("plan-")


def examples_of(mode):
    """"ex", "ex-retry2", "ex-select3"처럼 공개 사례의 입력과 기대값을 첫 요청부터 넣는 조건인지."""
    return str(mode or "") == "ex" or str(mode or "").startswith("ex-")


def base_of(mode):
    """앞에 붙은 "plan-"이나 "ex-"를 뺀 나머지 흐름. "plan"과 "ex"는 기존 흐름(None), "ex-select3"은 "select3"이다.

    두 접두어를 겹쳐 쓰는 조건("ex-plan-select3")은 받지 않는다.
    """
    for prefix, found in (("plan", plan_of(mode)), ("ex", examples_of(mode))):
        if found:
            return str(mode)[len(prefix) + 1:] or None
    return mode


def retries_of(mode):
    """"retry3"처럼 적은 조건의 재시도 횟수. 그런 조건이 아니면 None. 앞의 "plan-"은 떼고 본다."""
    found = re.fullmatch(r"retry([1-9][0-9]?)", str(base_of(mode) or ""))
    return int(found.group(1)) if found else None


def candidates_of(mode):
    """"select3"처럼 적은 조건의 후보 수. 그런 조건이 아니면 None.

    같은 첫 요청으로 답을 여러 개 받아 공개 사례를 통과한 첫 답을 내는 흐름이다. 실패 내용은 전달하지 않는다.
    """
    found = re.fullmatch(r"select([2-9])", str(base_of(mode) or ""))
    return int(found.group(1)) if found else None


def variant(model, mode):
    """기존 흐름과 다른 조건은 표에서 따로 보이도록 모델 이름 뒤에 방식을 붙인다."""
    if mode == "first":
        return model + " · 첫 답만"
    if plan_of(mode):
        return variant(model, base_of(mode)) + " · 말로 먼저"
    if examples_of(mode):
        return variant(model, base_of(mode)) + " · 예시 먼저"
    if candidates_of(mode):
        return "%s · 후보 %d개" % (model, candidates_of(mode))
    if retries_of(mode):
        return "%s · 재시도 %d회" % (model, retries_of(mode))
    return model + SELF_CHECK_MARK[mode] if mode else model


def read_runs(path):
    if not path.is_file():
        return []
    with path.open(encoding="utf-8") as handle:
        runs = [json.loads(line) for line in handle if line.strip()]
    for run in runs:
        run["baseModel"] = run["model"]
        run["model"] = variant(run["model"], mode_of(run))
    return runs


def seed_of(run):
    """시드를 기록하기 전의 실행은 반복 번호로 구분한다."""
    return run["seed"] if "seed" in run else "반복 %s" % run.get("repeat", 1)


def key(run):
    return (run["model"], run["evidence"], run["taskId"], str(seed_of(run)))


def fetch_json(url):
    with urllib.request.urlopen(url, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def model_conditions(ollama_url, models, *, live=False, temperature=0):
    """모델 이름을 Ollama가 가진 digest로 바꾼다. 못 찾으면 멈춘다(어떤 모델로 돌렸는지 남길 수 없으므로)."""
    base = ollama_url.rstrip("/")
    try:
        tags = fetch_json(base + "/api/tags").get("models", [])
        info = fetch_json(base + "/api/version")
        version = info.get("version", "")
    except (OSError, ValueError) as error:
        sys.exit("Ollama에 연결하지 못했습니다(%s): %s" % (base, error))
    limits = info.get("olcaLimits", {})
    if live and limits.get("stream") is False:
        sys.exit("연결한 서버는 LIVE 응답 스트리밍을 지원하지 않습니다. 실행을 시작하지 않았습니다.")
    if "temperature" in limits and temperature != limits["temperature"]:
        sys.exit("연결한 서버에서 허용하는 온도는 %s입니다. 실행을 시작하지 않았습니다." % limits["temperature"])
    digests = {}
    for model in models:
        names = (model, model + ":latest")
        found = [tag.get("digest", "") for tag in tags if tag.get("name") in names or tag.get("model") in names]
        if not found or not found[0]:
            sys.exit("Ollama에 모델이 없습니다: %s" % model)
        digests[model] = found[0]
    return digests, version


def commit_conditions():
    git = lambda *command: subprocess.run(("git",) + command, cwd=ROOT, stdout=subprocess.PIPE,
                                          stderr=subprocess.DEVNULL, text=True).stdout.strip()
    return git("rev-parse", "HEAD"), bool(git("status", "--porcelain", "--untracked-files=no"))


def check_bash():
    """판정 스크립트는 실행기가 `bash`로 띄운다. 여기서 같은 방식으로 한 번 띄워 보고, 안 되면 모델을 부르기 전에 멈춘다."""
    try:
        done = subprocess.run(["bash", "-c", "echo ok"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
        output = done.stdout.decode("utf-8", errors="replace").strip()
    except (OSError, subprocess.TimeoutExpired) as error:
        output = str(error)
    else:
        if done.returncode == 0 and output == "ok":
            return
    sys.exit("bash를 실행하지 못했습니다: %s\n판정 스크립트를 돌릴 수 없으므로 시작하지 않습니다. "
             "Windows에서 직접 돌리면 `bash`가 WSL로 연결되는데, 기본 WSL 배포판에 bash가 없으면 이렇게 됩니다. "
             "이전 실험을 돌린 환경(리눅스 셸)에서 실행하세요." % output)


def sent_seeds(run_directory):
    """실행 폴더에 남은, 모델에 실제로 나간 요청의 시드들."""
    try:
        sent = json.loads((Path(run_directory) / "model-requests.json").read_text(encoding="utf-8"))
        return [request["options"]["seed"] for request in sent.get("requests", [])]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def seed_mismatch(run):
    """새 기록은 순서·반복까지 검사한다. 이전 sentSeeds는 정렬된 고유값만 남겼다."""
    sent, seed = run.get("sentSeeds"), run.get("seed")
    if sent is None or seed is None:
        return False
    ordered = run.get("orderedSeeds", False)
    if not sent and not ordered:
        return False
    limit = candidates_of(run.get("selfCheck"))
    if limit:
        count = run.get("attempts", len(sent))
        return count > limit or sent != list(range(int(seed), int(seed) + count))
    return sent != [int(seed)] * (run.get("attempts", len(sent)) if ordered else 1)


def response_signals(run_directory, *, include_input=False):
    """실행 폴더의 model-requests.json에 남은 응답 쪽 기록을 센다. 기록 자체가 없으면(예전 실행) None."""
    try:
        requests = json.loads((Path(run_directory) / "model-requests.json").read_text(encoding="utf-8")).get("requests", [])
    except (OSError, ValueError, AttributeError):
        return None
    answered = [request["response"] for request in requests if isinstance(request, dict) and isinstance(request.get("response"), dict)]
    if requests and not answered and not any(isinstance(request, dict) and request.get("error") for request in requests):
        return None                                          # 응답 기록을 남기기 전의 실행기
    signals = {"requests": len(requests), "answered": len(answered),
            "doneReasonProvided": sum(1 for response in answered if response.get("doneReasonProvided")),
            "cutByLength": sum(1 for response in answered if response.get("doneReason") == "length"),
            "emptyContent": sum(1 for response in answered if response.get("emptyContent")),
            # 모델이 낸 토큰 수의 합(Ollama의 eval_count). 말로 먼저 쓰게 한 흐름에서 실제로 더 길게 썼는지 본다
            "outputTokens": sum(response["evalCount"] for response in answered if isinstance(response.get("evalCount"), int)),
            "numCtxSpecified": sum(1 for request in requests if isinstance(request, dict) and request.get("numCtxSpecified"))}
    if include_input:
        tokens = [r.get("promptEvalCount") for r in answered]
        signals["inputTokens"] = sum(tokens) if tokens and all(type(n) is int for n in tokens) else None
    return signals


def emit_live(kind, **fields):
    print("@live " + json.dumps(dict(type=kind, **fields), ensure_ascii=False), flush=True)


def run_live(command, timeout):
    """CLI의 이벤트만 즉시 전달한다. 기존 결과 JSON과 오류는 별도로 수집한다."""
    output, errors = [], []

    def forward(pipe):
        for line in pipe:
            if line.startswith(b"@live "):
                print(line.decode("utf-8"), end="", flush=True)
            elif line.startswith(b"{"):
                output.append(line)

    with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        readers = [threading.Thread(target=forward, args=(proc.stdout,)),
                   threading.Thread(target=lambda: errors.append(proc.stderr.read()))]
        for reader in readers:
            reader.start()
        try:
            proc.wait(timeout=timeout)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            for reader in readers:
                reader.join()
    return subprocess.CompletedProcess(command, proc.returncode, b"".join(output), b"".join(errors))


def check_memory_folder(before, fixed):
    if before.get("memorySha256") != fixed.get("memorySha256"):
        sys.exit("기억 파일이나 사용 여부가 달라졌습니다. 별도 --out 폴더를 쓰세요.")
    if fixed.get("memorySha256") and before.get("evidence") != fixed["evidence"]:
        sys.exit("기억 대조 조건이 바뀌었습니다. 별도 --out 폴더를 쓰세요.")


def run_one(args, class_path, model, task, seed, runs_dir, fixed, self_check, evidence=False):
    command = ["java", "-cp", class_path, "com.example.olca.coding.cli.CodingRunCli", "--task", task,
               "--model", model, "--seed", str(seed), "--ollama-url", args.ollama_url,
               "--runtime", args.runtime, "--quiet",
               "--root", str(ROOT), "--tasks-dir", args.tasks_dir, "--runs-dir", str(runs_dir),
               "--policy-version", args.policy_version]
    if self_check == "first":
        command.append("--first-only")
    elif retries_of(self_check):
        command += ["--retries", str(retries_of(self_check))]
    elif candidates_of(self_check):
        command += ["--candidates", str(candidates_of(self_check))]
    if args.fresh_model:
        command.append("--fresh-model")
    if args.temperature:
        command += ["--temperature", repr(args.temperature)]
    if evidence:
        command += ["--memory", "--memory-sha256", fixed["memorySha256"]]
    record = {"model": model, "evidence": evidence, "taskId": task, "seed": seed, "runtime": args.runtime,
              "temperature": args.temperature or 0, "commit": fixed["commit"], "modelDigest": fixed["models"][model],
              "selfCheck": self_check or False, "freshModel": bool(args.fresh_model)}
    started = time.time()
    try:
        if getattr(args, "dev_events", False):
            done = run_live(command + ["--dev-events"], args.run_timeout)
        else:
            done = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  timeout=args.run_timeout)
        lines = [line for line in done.stdout.decode("utf-8", errors="replace").splitlines() if line.startswith("{")]
        if done.returncode != 0 or not lines:
            raise RuntimeError(done.stderr.decode("utf-8", errors="replace").strip()[-500:] or "결과가 없습니다.")
        result = json.loads(lines[-1])
        if result.get("memoryEnabled", evidence) != evidence:
            raise RuntimeError("실행기의 기억 검색 설정이 계획과 다릅니다.")
        if result.get("selfCheckMode", self_check or "off") != (self_check or "off"):
            raise RuntimeError("실행기의 후보·재시도 흐름이 계획과 다릅니다.")
        if not evidence and result.get("evidenceCount", 0) != 0:
            raise RuntimeError("검색을 끈 실행에 기억이 기록됐습니다.")
        if evidence:
            trace = json.loads((Path(result["runDirectory"]) / "memory.json").read_text(encoding="utf-8"))
            if trace["sha256"] != fixed["memorySha256"]:
                raise RuntimeError("실행 기록의 기억 해시가 다릅니다.")
            if result.get("evidenceCount", len(trace["hits"])) != len(trace["hits"]):
                raise RuntimeError("실행 결과와 기억 검색 기록의 건수가 다릅니다.")
            record.update(memorySha256=trace["sha256"], memoryIds=[hit["id"] for hit in trace["hits"]],
                          evidenceCount=len(trace["hits"]), memoryCharacters=trace["characters"],
                          memoryLookupNanos=trace["lookupNanos"])
    except (subprocess.TimeoutExpired, RuntimeError, ValueError, OSError, KeyError, TypeError) as error:
        record.update(status="RUN_ERROR", detail=str(error))
    else:
        attempts = result.get("attempts") or []
        if getattr(args, "dev_events", False):
            for item in attempts:
                folder = Path(result["runDirectory"]) / item["directory"]
                try:
                    files = sorted(p.name for p in folder.iterdir() if p.suffix in (".java", ".py") and p.is_file())
                except OSError:
                    files = None
                emit_live("verdict", files=files, **{key: item.get(key) for key in (
                    "attempt", "outcome", "detail", "publicFailed", "holdoutFailed", "repeatedPreviousAnswer")})
        first = attempts[0] if attempts else {}
        record.update(
            status=result["status"], runId=result["runId"], detail=result.get("detail"),
            attempts=len(attempts),
            firstOutcome=first.get("outcome"), firstPublicFailed=first.get("publicFailed", 0),
            firstHoldoutFailed=first.get("holdoutFailed", 0),
            hardcodingSuspected=any(attempt.get("hardcodingSuspected") for attempt in attempts),
            repeatedAnswer=any(attempt.get("repeatedPreviousAnswer") for attempt in attempts),
            outcomes=[attempt.get("outcome") for attempt in attempts],
            lastPublicFailed=attempts[-1].get("publicFailed", 0) if attempts else 0,
            lastHoldoutFailed=attempts[-1].get("holdoutFailed", 0) if attempts else 0,
            judgeImages=sorted({attempt["imageId"] for attempt in attempts if attempt.get("imageId")}),
            sentSeeds=sent_seeds(result.get("runDirectory", "")), orderedSeeds=True,
            responseSignals=response_signals(result.get("runDirectory", ""), include_input="memorySha256" in fixed))
    record["seconds"] = round(time.time() - started, 1)
    return record


def plan_keys(models, tasks, seeds, evidence_options, self_check_options):
    """요청한 조합으로 예상 실행 목록을 만든다. 항목은 key(run)과 같은 모양의 목록이다."""
    return [[variant(model, self_check), evidence, task, str(seed)] for model in models for task in tasks for seed in seeds
            for evidence in evidence_options for self_check in self_check_options]


def runnable_flows(text):
    """명령줄의 흐름 설정을 조건 목록으로 바꾼다. 지원하지 않는 흐름이면 None."""
    modes = [mode.strip() for mode in str(text or "off").split(",") if mode.strip()]
    if not modes or any(mode not in ("first", "off") and not (retries_of(mode) or candidates_of(mode)) or base_of(mode) != mode
                        for mode in modes):
        return None
    return [None if mode == "off" else mode for mode in dict.fromkeys(modes)]


def options_of(evidence, self_check):
    """저장된 conditions.json의 근거·흐름 설정을 조건 목록으로 바꾼다. 옛 조건 이름도 읽는다. 설정이 잘못됐으면 None."""
    evidence_options = {"both": [False, True], "on": [True], "off": [False]}[evidence]
    named = {"on": ["basic"], "both": ["off", "basic"]}.get(self_check)
    modes = named or [mode.strip() for mode in str(self_check or "off").split(",") if mode.strip()]
    if not modes or any(mode not in ("plan", "ex") and not retries_of(mode) and not candidates_of(mode)
                        and (plan_of(mode) or examples_of(mode) or mode not in ("off","first") + SELF_CHECK_MODES)
                        for mode in modes):
        return evidence_options, None
    return evidence_options, [None if mode == "off" else mode for mode in dict.fromkeys(modes)]


def planned_from(conditions):
    """conditions.json에서 예상 실행 목록을 얻는다. (목록, 출처). 목록을 만들 수 없으면 (None, 사유)."""
    if not conditions:
        return None, "conditions.json 없음 — 예상 실행 목록 확인 불가"
    if conditions.get("plan"):
        return [tuple(item) for item in conditions["plan"]], "실행할 때 기록한 예상 실행 목록"
    try:
        evidence_options, self_check_options = options_of(conditions.get("evidence") or "both", conditions.get("selfCheck"))
        if self_check_options is None:
            raise ValueError
        keys = plan_keys(sorted(conditions["models"]), conditions["tasks"], conditions["seeds"], evidence_options, self_check_options)
    except (KeyError, TypeError, ValueError):
        return None, "conditions.json에 예상 실행 목록도, 목록을 만들 조건도 없음 — 확인 불가"
    return [tuple(item) for item in keys], ("예상 실행 목록이 기록되기 전의 폴더 — 마지막으로 실행한 명령의 조건으로 추정"
                                             "(여러 번 나눠 돌렸다면 앞선 명령의 조합은 '계획 밖'으로 나옵니다)")


def completion_of(plan, source, all_runs):
    """예상 실행 목록과 기록을 대조한다. all_runs는 같은 조건의 재실행을 포함한 runs.jsonl 전체."""
    lines = {}
    for run in all_runs:
        lines.setdefault(key(run), []).append(run)
    latest = {name: found[-1] for name, found in lines.items()}
    text = lambda name: {"model": name[0], "evidence": name[1], "taskId": name[2], "seed": name[3]}
    result = {"planSource": source, "runs": len(latest), "recordedLines": len(all_runs),
              "judged": sum(1 for run in latest.values() if counted(run)),
              "excluded": sum(1 for run in latest.values() if not counted(run)),
              "excludedRuns": [dict(text(name), status=run["status"], detail=" ".join(str(run.get("detail") or "").split())[:200])
                               for name, run in sorted(latest.items(), key=lambda item: tuple(map(str, item[0]))) if not counted(run)],
              "duplicates": [dict(text(name), statuses=[run["status"] for run in found])
                             for name, found in sorted(lines.items(), key=lambda item: tuple(map(str, item[0]))) if len(found) > 1]}
    if plan is not None:
        wanted = set(plan)
        order = lambda names: [text(name) for name in sorted(names, key=lambda name: tuple(map(str, name)))]
        result.update(planned=len(wanted), completed=sum(1 for name in wanted if name in latest and counted(latest[name])),
                      plannedExcluded=sum(1 for name in wanted if name in latest and not counted(latest[name])),
                      missing=len(wanted - set(latest)), missingRuns=order(wanted - set(latest)),
                      unplanned=len(set(latest) - wanted), unplannedRuns=order(set(latest) - wanted))
    return result


FAILURE_KINDS = ("컴파일 오류", "실행 중단(시간 초과·비정상 종료)", "사례 실패(값 불일치·사례 안의 예외)", "형식", "연산 제한", "확인 불가")


def failure_kind(run):
    """통과하지 못한 실행이 마지막에 어디서 막혔는지. 기록에 시도별 결과가 없으면 '확인 불가'."""
    if violation_kind(run):
        return "연산 제한" if violation_kind(run) == "operation" else "형식"
    last = (run.get("outcomes") or [None])[-1]
    return {"COMPILE_ERROR": "컴파일 오류", "TIMEOUT": "실행 중단(시간 초과·비정상 종료)", "CRASHED": "실행 중단(시간 초과·비정상 종료)",
            "TESTS_FAILED": "사례 실패(값 불일치·사례 안의 예외)", "FORMAT_ERROR": "형식", "OPERATION_BLOCKED": "연산 제한",
            "CASE_HARDCODED": "형식"}.get(last, "확인 불가")


def counted(run):
    """모델의 성적으로 셀 수 있는 실행인지. 환경 문제와 실행 오류는 뺀다."""
    return run["status"] not in ("ENV_UNVERIFIABLE", "RUN_ERROR")


PATHS = ("1차 통과", "후보 선택 후 통과", "후보 선택 실패", "형식 오류 후 통과", "고쳐서 통과", "같은 본문 반복 후 실패", "고쳤지만 실패",
         "형식 오류 후 실패", "형식 오류만 반복", "규칙 위반", "연산 제한 위반", "공개 사례만 통과")


def paths_for(runs):
    return PATHS + (("첫 답 실패",) if any(r.get("selfCheck") == "first" for r in runs) else ())


def path(run):
    """실행 하나가 어떤 길로 끝났는지. "고쳐서 통과"는 판정 실패 뒤 본문을 고쳐 비공개 사례까지 통과한 것이다."""
    status, outcomes = run["status"], run.get("outcomes") or []
    first = outcomes[0] if outcomes else run.get("firstOutcome")
    if status == "PASS_FIRST_TRY":
        return "1차 통과"
    if status == "FAIL_AFTER_RETRY" and run.get("lastPublicFailed") == 0 and run.get("lastHoldoutFailed", 0) > 0:
        return "공개 사례만 통과"
    if status == "FAIL_AFTER_RETRY" and run.get("selfCheck") == "first":
        return "첫 답 실패"
    if status == "PASS_SELECTED" or (status == "FAIL_AFTER_RETRY" and candidates_of(run.get("selfCheck"))):
        # 후보 선택 흐름은 고치지 않는다. 기존 경로 이름에 넣지 않는다.
        return "후보 선택 후 통과" if status == "PASS_SELECTED" else "후보 선택 실패"
    if status == "PASS_AFTER_FIX":
        return "형식 오류 후 통과" if first == "FORMAT_ERROR" else "고쳐서 통과"
    if status == "FAIL_AFTER_RETRY":
        if first == "FORMAT_ERROR":
            return "형식 오류만 반복" if set(outcomes) == {"FORMAT_ERROR"} else "형식 오류 후 실패"
        return "같은 본문 반복 후 실패" if run.get("repeatedAnswer") else "고쳤지만 실패"
    if status == "RULE_VIOLATION":
        return "연산 제한 위반" if violation_kind(run) == "operation" else "규칙 위반"
    return CELL.get(status, status)


def language(task_id):
    return task_id.split("-", 1)[0]


def rate(part, whole):
    return "-" if whole == 0 else "%d/%d (%.0f%%)" % (part, whole, 100.0 * part / whole)


def summarize(runs, plan=None, plan_source="예상 실행 목록 확인 불가"):
    all_runs = list(runs)
    latest = {}
    for run in runs:  # 같은 조건이 여러 번 기록됐으면 마지막 것만 쓴다(환경 문제 뒤 재실행).
        latest[key(run)] = run
    runs = list(latest.values())
    conditions = sorted({(run["model"], run["evidence"]) for run in runs} | {(name[0], name[1]) for name in plan or []},
                        key=lambda c: (c[0], not c[1]))
    tasks = sorted({run["taskId"] for run in runs} | {name[2] for name in plan or []})   # 실행이 없는 과제도 표에 남긴다

    def stats(selected):
        judged = [run for run in selected if counted(run)]
        count = lambda test: sum(1 for run in judged if test(run))
        return {
            "runs": len(selected), "judged": len(judged),
            "firstTryPass": count(lambda run: run["status"] == "PASS_FIRST_TRY"),
            "passAfterFix": count(lambda run: run["status"] == "PASS_AFTER_FIX"),
            "finalPass": count(lambda run: run["status"] in PASS_STATUSES),
            "failAfterRetry": count(lambda run: run["status"] == "FAIL_AFTER_RETRY" and run.get("selfCheck") != "first"),
            "formatViolation": count(lambda run: violation_kind(run) == "format"),
            "operationViolation": count(lambda run: violation_kind(run) == "operation"),
            "hardcodingSuspected": count(lambda run: run.get("hardcodingSuspected")),
            "repeatedAnswer": count(lambda run: run.get("repeatedAnswer")),
            "withEvidence": count(lambda run: run.get("evidenceCount", 0) > 0),
            "formatErrorSeen": count(lambda run: "FORMAT_ERROR" in (run.get("outcomes") or [])),
            "testsRan": count(lambda run: any(outcome in ("PASSED", "TESTS_FAILED", "TIMEOUT")
                                              for outcome in (run.get("outcomes") or []))),
            "operationBlockedSeen": count(lambda run: "OPERATION_BLOCKED" in (run.get("outcomes") or [])),
            "notCounted": len(selected) - len(judged),
        }

    def distinct(name):
        values = []
        for run in runs:
            for value in (run.get(name) if isinstance(run.get(name), list) else [run.get(name)]):
                if value is not None and value not in values:
                    values.append(value)
        return values

    excluded = [run for run in runs if not counted(run)]
    summary = {"conditions": [], "tasks": tasks, "pairs": [], "seeds": [], "taskPairs": [],
               "setup": {"commits": distinct("commit"), "modelDigests": distinct("modelDigest"),
                         # 흐름(자체 검증·재시도)을 붙이기 전의 모델 이름별 digest. 한 모델에 둘 이상이면 조건이 섞인 것이다.
                         "digestsByModel": {base: sorted({run["modelDigest"] for run in runs if run["baseModel"] == base
                                                           and run.get("modelDigest")})
                                            for base in sorted({run["baseModel"] for run in runs})},
                         "flowChanged": [{"model": run["model"], "taskId": run["taskId"], "seed": str(seed_of(run)),
                                          "requested": mode_of(run), "effective": run["effectiveSelfCheck"],
                                          "reasons": run.get("analysisFailures") or []}
                                         for run in runs if mode_of(run) in SELF_CHECK_MODES and run.get("effectiveSelfCheck")
                                         and run["effectiveSelfCheck"] != mode_of(run)],
                         "flowUnknown": sum(1 for run in runs if mode_of(run) == "diagnose" and counted(run)
                                            and not run.get("effectiveSelfCheck")),
                         "responseSignals": {name: sum((run.get("responseSignals") or {}).get(name, 0) for run in runs)
                                             for name in ("requests", "answered", "doneReasonProvided", "cutByLength",
                                                          "emptyContent", "numCtxSpecified")},
                         "runsWithoutResponseSignals": sum(1 for run in runs if counted(run) and not run.get("responseSignals")),
                         "runsWithoutDigest": sum(1 for run in runs if not run.get("modelDigest")),
                         "runsWithoutCommit": sum(1 for run in runs if not run.get("commit")),
                         "seeds": sorted({str(seed_of(run)) for run in runs}), "runtimes": distinct("runtime"),
                         "temperatures": sorted({float(run.get("temperature") or 0) for run in runs}),
                         "judgeImages": distinct("judgeImages"),
                         "seedMismatches": sum(seed_mismatch(run) for run in runs)},
               "completion": completion_of(plan, plan_source, all_runs), "languages": []}
    paths = paths_for(runs)
    for model, evidence in conditions:
        selected = [run for run in runs if run["model"] == model and run["evidence"] == evidence]
        entry = {"model": model, "evidence": evidence, "all": stats(selected)}
        entry["paths"] = {name: sum(1 for run in selected if counted(run) and path(run) == name) for name in paths}
        for seed in sorted({str(seed_of(run)) for run in selected}):
            summary["seeds"].append({"model": model, "evidence": evidence, "seed": seed, **stats(
                [run for run in selected if str(seed_of(run)) == seed])})
        for name in sorted({language(run["taskId"]) for run in selected}):
            entry[name] = stats([run for run in selected if language(run["taskId"]) == name])
            judged = [run for run in selected if language(run["taskId"]) == name and counted(run)]
            failed = [run for run in judged if run["status"] not in PASS_STATUSES]
            violations = sum(1 for run in judged if run["status"] == "RULE_VIOLATION")
            summary["languages"].append({
                "model": model, "evidence": evidence, "language": name, "judged": len(judged),
                "finalPass": len(judged) - len(failed), "ruleViolations": violations,
                "judgedWithoutViolations": len(judged) - violations,
                "failures": {kind: sum(1 for run in failed if failure_kind(run) == kind) for kind in FAILURE_KINDS}})
        summary["conditions"].append(entry)

    # 같은 모델, 같은 과제, 같은 시드에서 근거 있음과 없음을 짝지어 비교한다.
    for model in sorted({run["model"] for run in runs}):
        pair_key = lambda r: (r["taskId"], str(seed_of(r)))
        with_evidence = {pair_key(r): r for r in runs if r["model"] == model and r["evidence"]}
        without = {pair_key(r): r for r in runs if r["model"] == model and not r["evidence"]}
        shared = [k for k in with_evidence if k in without and counted(with_evidence[k]) and counted(without[k])]
        sides = {"onlyWithRecorded": sum(1 for k in with_evidence if k not in without),
                 "onlyWithoutRecorded": sum(1 for k in without if k not in with_evidence),
                 "bothRecordedButExcluded": sorted(k[0] if len({x[1] for x in with_evidence}) == 1 else "%s(시드 %s)" % k
                                                   for k in with_evidence if k in without and k not in shared)}
        if not shared:
            if with_evidence and without:
                summary["pairs"].append({"model": model, "pairs": 0, "sides": sides})
            continue
        passed = lambda run: run["status"] in PASS_STATUSES
        first = lambda run: run["status"] == "PASS_FIRST_TRY"
        seeds = sorted({k[1] for k in shared})
        name = lambda k: k[0] if len(seeds) == 1 else "%s(시드 %s)" % k

        def tally(test, chosen):
            return {"both": sum(1 for k in chosen if test(with_evidence[k]) and test(without[k])),
                    "onlyWith": sum(1 for k in chosen if test(with_evidence[k]) and not test(without[k])),
                    "onlyWithout": sum(1 for k in chosen if test(without[k]) and not test(with_evidence[k])),
                    "neither": sum(1 for k in chosen if not test(with_evidence[k]) and not test(without[k]))}

        summary["pairs"].append({
            "model": model, "pairs": len(shared), "sides": sides,
            "firstTryGained": sorted(name(k) for k in shared if first(with_evidence[k]) and not first(without[k])),
            "firstTryLost": sorted(name(k) for k in shared if first(without[k]) and not first(with_evidence[k])),
            "finalGained": sorted(name(k) for k in shared if passed(with_evidence[k]) and not passed(without[k])),
            "finalLost": sorted(name(k) for k in shared if passed(without[k]) and not passed(with_evidence[k])),
            "bySeed": [{"seed": seed, "pairs": sum(1 for k in shared if k[1] == seed),
                        "firstTry": tally(first, [k for k in shared if k[1] == seed]),
                        "final": tally(passed, [k for k in shared if k[1] == seed])} for seed in seeds],
            "total": {"firstTry": tally(first, shared), "final": tally(passed, shared)},
            # 근거 기능을 켰어도 예제가 하나도 들어가지 않은 실행은 근거 없음과 같은 프롬프트다.
            "delivered": {"pairs": sum(1 for k in shared if with_evidence[k].get("evidenceCount", 0) > 0),
                          "final": tally(passed, [k for k in shared if with_evidence[k].get("evidenceCount", 0) > 0])},
        })
        all_seeds = sorted({k[1] for k in list(with_evidence) + list(without)})
        cell = lambda found, k: path(found[k]) if k in found else "-"
        summary["taskPairs"].append({"model": model, "seeds": all_seeds, "rows": [
            {"taskId": task, "cells": [{"seed": seed, "without": cell(without, (task, seed)),
                                        "with": cell(with_evidence, (task, seed))} for seed in all_seeds]}
            for task in tasks]})
    summary["selfCheckPairs"] = []
    for base in sorted({run["baseModel"] for run in runs}):
        for evidence in (False, True):
            cell = lambda r: (r["taskId"], str(seed_of(r)))
            recorded = [r for r in runs if r["baseModel"] == base and r["evidence"] == evidence]
            present = {mode_of(r) for r in recorded}
            prefixed = lambda m: plan_of(m) or examples_of(m)
            retry_modes = sorted((m for m in present if retries_of(m) and not prefixed(m)), key=retries_of)
            checks = [m for m in SELF_CHECK_MODES if m in present] + sorted(
                m for m in present if candidates_of(m) and not prefixed(m))
            # 말로 먼저 쓴 조건은 그것만 뺀 같은 흐름과 짝짓는다("plan-select3"은 "select3"과, "plan"은 기존 흐름과).
            # 예시를 먼저 준 조건도 같은 방식으로 짝짓는다("ex-select3"은 "select3"과).
            plan_pairs = [(base_of(m), m) for m in sorted(m for m in present if prefixed(m))]
            # 기존 흐름(재시도 1회)과 짝짓고, 재시도 횟수를 늘린 조건이 있으면 자체 검증을 그것과도 짝짓는다.
            for reference, mode in ([(None, m) for m in retry_modes + checks]
                                    + [(r, m) for r in retry_modes for m in checks] + plan_pairs):
                checked = {cell(r): r for r in recorded if mode_of(r) == mode}
                plain = {cell(r): r for r in recorded if mode_of(r) == reference}
                shared = sorted(k for k in checked if k in plain and counted(checked[k]) and counted(plain[k]))
                sides = {"onlyConditionRecorded": sum(1 for k in checked if k not in plain),
                         "onlyReferenceRecorded": sum(1 for k in plain if k not in checked),
                         "bothRecordedButExcluded": sorted(k[0] for k in checked if k in plain and k not in shared)}
                if not shared and not (checked and plain):
                    continue
                passed = lambda run: run["status"] in PASS_STATUSES
                first = lambda run: run["status"] == "PASS_FIRST_TRY"
                tally = lambda test: {
                    "both": sum(1 for k in shared if test(checked[k]) and test(plain[k])),
                    "onlyWith": sum(1 for k in shared if test(checked[k]) and not test(plain[k])),
                    "onlyWithout": sum(1 for k in shared if test(plain[k]) and not test(checked[k])),
                    "neither": sum(1 for k in shared if not test(checked[k]) and not test(plain[k]))}
                summary["selfCheckPairs"].append({
                    "model": variant(base, mode), "against": variant(base, reference), "evidence": evidence,
                    "pairs": len(shared), "sides": sides, "firstTry": tally(first),
                    "final": tally(passed),
                    "gained": [k[0] for k in shared if passed(checked[k]) and not passed(plain[k])],
                    "lost": [k[0] for k in shared if passed(plain[k]) and not passed(checked[k])]})
    return summary, runs, conditions


def markdown(summary, runs, conditions):
    paths = paths_for(runs)
    label = lambda evidence: "근거 있음" if evidence else "근거 없음"
    lines = ["# 코딩 과제 실험 결과", "",
             "\"1차 통과\"와 \"최종 통과\"의 분모는 환경 문제와 실행 오류(마지막 열)를 뺀 전체 실행입니다. 규칙 위반도 분모에 들어갑니다.",
             "\"1차 통과\"는 재시도 없이 통과한 비율, \"최종 통과\"는 수정 또는 후보 선택을 마친 뒤의 비율입니다. 후보 선택은 같은 요청으로 새 답을 받고, 재시도는 이전 실패를 알려 줍니다.",
             "\"형식 위반\"은 고정 선언을 바꾸거나 경계 표시를 없애 즉시 중단된 실행, \"연산 제한 위반\"은 허용되지 않은 연산을 써서 그대로 끝난 실행입니다.",
             "자체 검증에서는 연산이 차단돼도 고칠 기회가 있어 여기에 들어가지 않습니다. 차단된 시도가 있었던 실행은 \"답안이 어디까지 갔는지\" 표에서 셉니다.",
             "재시도로 넘어간 형식 오류는 \"형식 위반\"에 들어가지 않습니다. 아래 \"답안이 어디까지 갔는지\" 표에서 따로 셉니다.",
             "\"실행된 답안 중 통과\"는 형식 위반으로 즉시 중단된 실행만 분모에서 뺀 최종 통과율입니다. 형식 오류나 연산 차단만 반복해 테스트가 한 번도 돌지 않은 실행은 분모에 남습니다.",
             "테스트가 한 번이라도 돈 실행만 분모로 한 값은 \"답안이 어디까지 갔는지\" 표의 \"테스트가 돈 실행 중 통과\"입니다.",
             "\"재시도에서 같은 답\"은 실패 내용을 받고도 이전과 같은 본문을 다시 낸 실행 수입니다.", ""]
    if any(run.get("memorySha256") for run in runs):
        lines += ["이 실험의 ‘근거 있음’은 기억 검색을 켠 조건입니다. 실제로 검색 결과를 넣은 건수는 "
                  "evidenceCount가 1 이상인 실행으로 구분합니다. 검색 결과가 없으면 요청은 기본 조건과 같습니다.", ""]
    if any(run["runtime"] != "docker" for run in runs):
        lines += ["**주의: 격리되지 않은 판정 환경(local)에서 돌린 실행이 들어 있습니다. 근거 자료로 쓰면 안 됩니다.**", ""]
    setup, completion = summary["setup"], summary["completion"]
    listed = lambda values: ", ".join(str(value) for value in values) if values else "기록 없음"
    lines += ["## 실험 조건과 완료 건수", "",
              "- 시험한 커밋: %s" % listed(setup["commits"]),
              "- 모델 digest: %s" % listed(setup["modelDigests"]),
              "- 시드: %s (온도 %s)" % (listed(setup["seeds"]), ", ".join("%g" % value for value in setup.get("temperatures", [0.0])) or "0"),
              "- 모델 요청마다 모델을 새로 올린 실행: %d회 / %d회 (올리지 않은 실행은 직전 요청에 따라 응답이 달라질 수 있습니다)" % (
                  sum(1 for run in runs if run.get("freshModel")), len(runs)),
              "- 판정 환경: %s · 판정 이미지 id %d가지(시도마다 새로 만든 이미지의 id라 실행마다 다릅니다. 목록은 summary.json)" % (
                  listed(setup["runtimes"]), len(setup["judgeImages"])),
              "- 기록된 실행 %d회 중 집계 대상 실행 %d회(답안 실행 전에 중단된 규칙 위반 포함), 제외 %d회(환경 문제·실행 오류. 사유는 맨 아래)" % (
                  completion["runs"], completion["judged"], completion["excluded"]),
              "- 예상 실행 목록: %s" % completion["planSource"]]
    if completion.get("planned") is not None:
        lines.append("- 예상 실행 %d회 = 완료 %d + 제외 %d + 누락 %d. 예상 목록에 없는 기록(계획 밖) %d회." % (
            completion["planned"], completion["completed"], completion["plannedExcluded"], completion["missing"],
            completion["unplanned"]))
    lines.append("- 같은 조건이 두 번 이상 기록된 경우 %d건(마지막 기록을 씀. 목록은 맨 아래와 summary.json)" % len(completion["duplicates"]))
    mixed = {base: found for base, found in setup.get("digestsByModel", {}).items() if len(found) > 1}
    if mixed:
        lines.append("- **주의: 같은 모델에 서로 다른 digest가 섞여 있습니다. 이 모델의 짝 비교는 조건이 같지 않습니다: %s**" % "; ".join(
            "%s → %s" % (base, ", ".join(found)) for base, found in sorted(mixed.items())))
    if setup.get("runsWithoutDigest"):
        lines.append("- 모델 digest가 기록되지 않은 실행 %d회 — 모델이 같았는지 확인 불가" % setup["runsWithoutDigest"])
    if len(setup["commits"]) > 1:
        lines.append("- **주의: 커밋이 실행마다 다릅니다. 짝 비교의 조건이 같지 않습니다.**")
    if setup.get("runsWithoutCommit"):
        lines.append("- 커밋이 기록되지 않은 실행 %d회 — 확인 불가" % setup["runsWithoutCommit"])
    for change in setup.get("flowChanged", []):
        lines.append("- **요청한 흐름과 실제 흐름이 다른 실행**: %s · %s · 시드 %s — 요청 %s, 실제 %s (사유: %s)" % (
            change["model"], change["taskId"], change["seed"], change["requested"], change["effective"],
            "; ".join(" ".join(str(reason).split())[:120] for reason in change["reasons"]) or "기록 없음"))
    if setup.get("flowUnknown"):
        lines.append("- 원인 분석이 실제로 전달됐는지 기록이 없는 diagnose 실행 %d회 — 확인 불가(이 기록을 남기기 전의 실행)" % setup["flowUnknown"])
    signals = setup.get("responseSignals") or {}
    if signals.get("requests"):
        lines.append("- 모델 요청 %d개 중 응답 기록 %d개: 서버가 종료 사유를 준 응답 %d개, 그중 길이 제한으로 끝난 응답 %d개, 빈 응답 %d개. "
                     "컨텍스트 크기를 지정한 요청 %d개(나머지는 서버 기본값). 판정에는 반영하지 않은 기록입니다." % (
                         signals["requests"], signals["answered"], signals["doneReasonProvided"], signals["cutByLength"],
                         signals["emptyContent"], signals["numCtxSpecified"]))
    if setup.get("runsWithoutResponseSignals"):
        lines.append("- 응답 종료 사유·빈 응답 기록이 없는 실행 %d회 — 잘린 응답이 있었는지 확인 불가(이 기록을 남기기 전의 실행)"
                     % setup["runsWithoutResponseSignals"])
    if setup["seedMismatches"]:
        lines.append("- **주의: 흐름별 예상 시드와 모델에 실제로 나간 시드가 다른 실행이 %d회 있습니다.**" % setup["seedMismatches"])
    elif any(run.get("sentSeeds") for run in runs):
        lines.append("- 모델에 실제로 나간 요청의 시드가 설정한 시드와 같음을 실행마다 확인했습니다(model-requests.json).")
    lines += ["", "## 조건별 요약", "",
              "| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for entry in summary["conditions"]:
        for scope in ["all"] + sorted(name for name in entry if name not in ("model", "evidence", "all", "paths")):
            s = entry[scope]
            lines.append("| %s | %s | %s | %s | %s | %s | %d | %d | %d | %d | %d | %d | %d | %d |" % (
                entry["model"], label(entry["evidence"]), "전체" if scope == "all" else scope,
                rate(s["firstTryPass"], s["judged"]), rate(s["finalPass"], s["judged"]),
                rate(s["finalPass"], s["judged"] - s["formatViolation"]), s["passAfterFix"], s["failAfterRetry"],
                s["repeatedAnswer"],                s["formatViolation"], s["operationViolation"], s["hardcodingSuspected"], s["withEvidence"],
                s["notCounted"]))
    if summary.get("languages"):
        lines += ["", "## 언어별: 통과율의 두 분모와 통과하지 못한 이유", "",
                  "언어마다 허용 연산과 형식 규칙이 달라, 통과율만으로 언어를 비교하면 풀이의 차이와 규칙의 차이가 섞입니다. "
                  "\"전체 통과\"의 분모는 집계 대상 전체, \"규칙 위반을 뺀 통과\"의 분모는 거기서 규칙 위반으로 끝난 실행을 뺀 것입니다. "
                  "뒤의 열은 통과하지 못한 실행이 마지막 시도에서 막힌 곳입니다. \"사례 실패\"에는 값이 달랐던 경우와 사례 안에서 예외가 난 경우가 함께 들어 있고, "
                  "이 표의 기록만으로는 둘을 나눌 수 없습니다.", "",
                  "| 모델 | 근거 | 언어 | 전체 통과 | 규칙 위반을 뺀 통과 | " + " | ".join(FAILURE_KINDS) + " |",
                  "|---|---|---|---|---|" + "---|" * len(FAILURE_KINDS)]
        for row in summary["languages"]:
            lines.append("| %s | %s | %s | %s | %s | %s |" % (
                row["model"], label(row["evidence"]), row["language"], rate(row["finalPass"], row["judged"]),
                rate(row["finalPass"], row["judgedWithoutViolations"]),
                " | ".join(str(row["failures"][kind]) for kind in FAILURE_KINDS)))
    lines += ["", "## 실행이 끝난 길", "",
              "후보 선택 중 공개 사례를 모두 통과하고 비공개 사례에서 실패한 실행은 ‘공개 사례만 통과’에만 셉니다.",
              "\"형식 오류 후 통과\"는 1차 응답이 형식 오류라 실행되지 않았고 재시도에서 통과한 실행입니다.",
              "\"고쳐서 통과\"는 1차가 판정에서 실패한 뒤 본문을 고쳐 비공개 사례까지 통과한 실행입니다.",
              "\"같은 본문 반복 후 실패\"는 실패 내용을 받고도 같은 본문을 다시 보내 실패한 실행입니다.", "",
              "| 모델 | 근거 | " + " | ".join(paths) + " |", "|---|---|" + "---|" * len(paths)]
    for entry in summary["conditions"]:
        lines.append("| %s | %s | %s |" % (entry["model"], label(entry["evidence"]),
                                         " | ".join(str(entry["paths"][name]) for name in paths)))
    lines += ["", "## 답안이 어디까지 갔는지", "",
              "\"형식 오류를 겪은 실행\"은 어느 시도에서든 응답이 형식 오류로 실행되지 않은 적이 있는 실행입니다(뒤에 통과한 것 포함).",
              "\"연산이 차단된 적 있는 실행\"은 자체 검증에서 허용되지 않은 연산 때문에 실행되지 않은 시도가 있었던 실행입니다(뒤에 통과한 것 포함).",
              "\"답안 테스트가 돈 실행\"은 답안이 한 번이라도 판정 사례로 실행된 실행입니다. 나머지는 풀이를 재지 못했습니다.", "",
              "| 모델 | 근거 | 집계 대상 | 형식 오류를 겪은 실행 | 연산이 차단된 적 있는 실행 | 답안 테스트가 돈 실행 | 근거 예제가 들어간 실행 | 최종 통과 | 테스트가 돈 실행 중 통과 |",
              "|---|---|---|---|---|---|---|---|---|"]
    for entry in summary["conditions"]:
        a = entry["all"]
        lines.append("| %s | %s | %d | %d | %d | %d | %d | %d | %s |" % (
            entry["model"], label(entry["evidence"]), a["judged"], a["formatErrorSeen"], a["operationBlockedSeen"],
            a["testsRan"], a["withEvidence"], a["finalPass"], rate(a["finalPass"], a["testsRan"])))
    lines += ["", "## 시드별 요약", "", "| 모델 | 시드 | 근거 | 1차 통과 | 최종 통과 | 제외 |", "|---|---|---|---|---|---|"]
    for s in sorted(summary["seeds"], key=lambda s: (s["model"], s["seed"], s["evidence"])):
        lines.append("| %s | %s | %s | %s | %s | %d |" % (
            s["model"], s["seed"], label(s["evidence"]), rate(s["firstTryPass"], s["judged"]),
            rate(s["finalPass"], s["judged"]), s["notCounted"]))
    if summary["pairs"]:
        lines += ["", "## 근거 있음과 없음 비교", "",
                  "같은 모델, 같은 과제, 같은 시드에서 두 조건이 모두 집계 대상인 경우를 짝지었습니다. "
                  "형식 오류나 규칙 위반으로 답안 테스트가 한 번도 돌지 않은 실행도 짝에 들어갑니다.", ""]
        for pair in summary["pairs"]:
            names = lambda tasks: ", ".join(tasks) if tasks else "없음"
            sides = pair.get("sides") or {}
            side_line = "- 분모: 양쪽 모두 집계 대상인 짝 %d개. 근거 있음만 기록된 조건 %d개, 근거 없음만 기록된 조건 %d개, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝 %d개%s" % (
                pair["pairs"], sides.get("onlyWithRecorded", 0), sides.get("onlyWithoutRecorded", 0),
                len(sides.get("bothRecordedButExcluded", [])),
                (": " + ", ".join(sides["bothRecordedButExcluded"])) if sides.get("bothRecordedButExcluded") else "")
            if not pair["pairs"]:
                lines += ["### %s (짝 0개)" % pair["model"], "", side_line, ""]
                continue
            lines += ["### %s (짝 %d개)" % (pair["model"], pair["pairs"]), "", side_line,
                      "- 근거를 넣어 1차 통과로 바뀐 과제 %d개: %s" % (len(pair["firstTryGained"]), names(pair["firstTryGained"])),
                      "- 근거를 넣어 1차 통과를 잃은 과제 %d개: %s" % (len(pair["firstTryLost"]), names(pair["firstTryLost"])),
                      "- 근거를 넣어 최종 통과로 바뀐 과제 %d개: %s" % (len(pair["finalGained"]), names(pair["finalGained"])),
                      "- 근거를 넣어 최종 통과를 잃은 과제 %d개: %s" % (len(pair["finalLost"]), names(pair["finalLost"])), "",
                      "| 시드 | 짝 | 기준 | 둘 다 통과 | 근거 있을 때만 | 근거 없을 때만 | 둘 다 실패 |", "|---|---|---|---|---|---|---|"]
            rows = [(str(item["seed"]), item["pairs"], item) for item in pair["bySeed"]]
            rows.append(("전체", pair["pairs"], pair["total"]))
            for seed, count, item in rows:
                for title, name in (("1차 통과", "firstTry"), ("최종 통과", "final")):
                    t = item[name]
                    lines.append("| %s | %d | %s | %d | %d | %d | %d |" % (
                        seed, count, title, t["both"], t["onlyWith"], t["onlyWithout"], t["neither"]))
            d = pair["delivered"]
            lines += ["", "근거가 실제로 들어간 짝 %d개만 보면(최종 통과): 둘 다 통과 %d, 근거 있을 때만 %d, 근거 없을 때만 %d, 둘 다 실패 %d" % (
                d["pairs"], d["final"]["both"], d["final"]["onlyWith"], d["final"]["onlyWithout"], d["final"]["neither"]), ""]
    if summary["selfCheckPairs"]:
        lines += ["", "## 자체 검증 있음과 없음 비교", "",
                  "같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 \"비교 대상\" 조건과 짝지었습니다. 자체 검증은 제출 전에 "
                  "답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.",
                  "\"재시도 N회\"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 "
                  "자체 검증을 이 조건과 짝지은 줄이 \"더 많이 고쳐서\"가 아닌 차이를 보여 줍니다.",
                  "\"+방향\"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, \"+원인\"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.", "",
                  "\"짝\"은 양쪽 모두 집계 대상인 수입니다. 한쪽만 기록된 조건과, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝은 뒤의 세 열에 따로 적습니다.", "",
                  "| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 | 조건만 기록 | 비교 대상만 기록 | 제외된 짝 |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for item in summary["selfCheckPairs"]:
            sides = item.get("sides") or {}
            for title, name in (("1차 통과", "firstTry"), ("최종 통과", "final")):
                t = item[name]
                lines.append("| %s | %s | %s | %d | %s | %d | %d | %d | %d | %d | %d | %d |" % (
                    item["model"], item.get("against", ""), label(item["evidence"]), item["pairs"], title, t["both"], t["onlyWith"],
                    t["onlyWithout"], t["neither"], sides.get("onlyConditionRecorded", 0), sides.get("onlyReferenceRecorded", 0),
                    len(sides.get("bothRecordedButExcluded", []))))
        for item in summary["selfCheckPairs"]:
            names = lambda tasks: ", ".join(tasks) if tasks else "없음"
            lines += ["", "- %s (비교 대상 %s) · %s: 이 조건에서만 최종 통과한 과제 %d개: %s" % (
                item["model"], item.get("against", ""), label(item["evidence"]), len(item["gained"]), names(item["gained"])),
                      "- %s (비교 대상 %s) · %s: 비교 대상에서만 최종 통과한 과제 %d개: %s" % (
                item["model"], item.get("against", ""), label(item["evidence"]), len(item["lost"]), names(item["lost"]))]
    for table in summary["taskPairs"]:
        lines += ["", "## 과제별·시드별 짝 비교 (%s)" % table["model"], "",
                  "칸은 \"근거 없음 → 근거 있음\" 순서입니다.", "",
                  "| 과제 | " + " | ".join("시드 %s" % seed for seed in table["seeds"]) + " |",
                  "|---|" + "---|" * len(table["seeds"])]
        for row in table["rows"]:
            lines.append("| %s | %s |" % (row["taskId"], " | ".join(
                "%s → %s" % (cell["without"], cell["with"]) for cell in row["cells"])))
    lines += ["", "## 과제별 결과", "",
              "| 과제 | " + " | ".join("%s · %s" % (model, label(evidence)) for model, evidence in conditions) + " |",
              "|---|" + "---|" * len(conditions)]
    for task in summary["tasks"]:
        cells = []
        for model, evidence in conditions:
            found = sorted((run for run in runs if (run["model"], run["evidence"], run["taskId"]) == (model, evidence, task)),
                           key=lambda run: str(seed_of(run)))
            cells.append(", ".join(CELL.get(violation_kind(run) or run["status"], run["status"]) for run in found) or "-")
        lines.append("| %s | %s |" % (task, " | ".join(cells)))
    violations = [run for run in runs if run["status"] in ("RULE_VIOLATION", "RUN_ERROR", "ENV_UNVERIFIABLE")]
    if violations:
        lines += ["", "## 규칙 위반, 환경 문제, 실행 오류의 사유", ""]
        for run in sorted(violations, key=key):
            lines.append("- %s · %s · %s · 시드 %s · %s: %s" % (run["model"], label(run["evidence"]), run["taskId"],
                                                      seed_of(run), CELL.get(run["status"], run["status"]),
                                                      " ".join(str(run.get("detail") or "").split())[:200]))
    if completion.get("missingRuns") or completion.get("unplannedRuns") or completion["duplicates"]:
        lines += ["", "## 예상 실행 목록과 다른 점", ""]
        show = lambda item: "%s · %s · %s · 시드 %s" % (item["model"], label(item["evidence"]), item["taskId"], item["seed"])
        lines += ["- 누락: " + show(item) for item in completion.get("missingRuns", [])]
        lines += ["- 계획 밖: " + show(item) for item in completion.get("unplannedRuns", [])]
        lines += ["- 중복 기록: %s — %s" % (show(item), " → ".join(CELL.get(status, status) for status in item["statuses"]))
                  for item in completion["duplicates"]]
    return "\n".join(lines) + "\n"


def main():
    args = parse_arguments()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    runs_file = out / "runs.jsonl"

    if not args.summarize_only:
        models = [model.strip() for model in args.models.split(",") if model.strip()]
        if not models:
            sys.exit("--models가 필요합니다.")
        try:
            seeds = [int(seed) for seed in args.seeds.split(",") if seed.strip()]
        except ValueError:
            sys.exit("--seeds는 쉼표로 구분한 정수여야 합니다.")
        if not seeds or len(set(seeds)) != len(seeds):
            sys.exit("--seeds에는 서로 다른 정수를 하나 이상 적어야 합니다.")
        if not 0 <= args.temperature <= 2:
            sys.exit("--temperature는 0 이상 2 이하여야 합니다.")
        tasks = task_ids(args.tasks_dir, args.tasks)
        evidence_options = {"off": [False], "on": [True], "both": [False, True]}[args.memory]
        self_check_options = runnable_flows(args.self_check)
        memory = {"liveStream": True} if args.dev_events else {}
        if args.memory != "off":
            memory["memorySha256"] = hashlib.sha256((ROOT / "memory/coding.tsv").read_bytes()).hexdigest()
            if runs_file.exists() and not (out / "conditions.json").is_file():
                sys.exit("기억 조건을 확인할 수 없는 기존 실행입니다. 별도 --out 폴더를 쓰세요.")
        if self_check_options is None:
            sys.exit("--flow에는 first(첫 답만), off, retry3(다시 받는 횟수 3), select3(후보 3개 중 공개 사례를 통과한 첫 답)을 쉼표로 구분해 적습니다.")
        check_bash()
        digests, ollama_version = model_conditions(args.ollama_url, models, live=args.dev_events,
                                                    temperature=args.temperature)
        commit, dirty = commit_conditions()
        if dirty:
            print("주의: 커밋되지 않은 변경이 있습니다. 기록되는 커밋과 실제 코드가 다를 수 있습니다.", file=sys.stderr)
        fixed = {"commit": commit, "uncommittedChanges": dirty, "models": digests, "ollamaVersion": ollama_version,
                 "seeds": seeds, "temperature": args.temperature or 0, "runtime": args.runtime, "tasks": tasks,
                 "evidence": args.memory, "selfCheck": args.self_check, **memory,
                 "freshModel": args.fresh_model, "ollamaUrl": args.ollama_url,
                 "policyVersion": args.policy_version,
                 "tasksDir": Path(args.tasks_dir).name, "taskDigests": task_digests(args.tasks_dir, tasks)}
        if os.getenv("OLCA_JUDGE_IMAGE_ID"):
            image = os.environ["OLCA_JUDGE_IMAGE_ID"]
            if args.runtime != "docker" or not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
                sys.exit("OLCA_JUDGE_IMAGE_ID에는 Docker의 전체 이미지 ID가 필요합니다.")
            fixed["judgeImageId"] = image
        plan = [tuple(item) for item in plan_keys(models, tasks, seeds, evidence_options, self_check_options)]
        invocation = {name: fixed[name] for name in ("commit", "uncommittedChanges", "models", "ollamaVersion", "ollamaUrl",
                                                      "tasks", "evidence", "selfCheck", "seeds")}
        conditions_file = out / "conditions.json"
        earlier_plan, history = [], []
        if conditions_file.is_file():
            before = json.loads(conditions_file.read_text(encoding="utf-8"))
            if before.get("judgeImageId") != fixed.get("judgeImageId"):
                sys.exit("고정 판정 이미지가 다릅니다. 별도 --out 폴더를 쓰세요.")
            if before.get("liveStream", False) != args.dev_events:
                sys.exit("LIVE 스트림과 일반 실행 기록은 다른 폴더에 보관하세요.")
            check_memory_folder(before, fixed)
            earlier_plan = planned_from(before)[0] or []
            history = before.get("invocations") or [{name: before.get(name) for name in invocation}]
            # 응답을 바꿀 수 있는 조건: 다르면 멈춘다. 오래된 기록에 값이 없으면 확인할 수 없다고 알리고 이어 간다.
            if "ollamaVersion" not in before:
                print("주의: 이전 실행의 Ollama 버전이 기록돼 있지 않아 같은지 확인 불가.", file=sys.stderr)
            elif before["ollamaVersion"] != ollama_version:
                sys.exit("이 폴더의 이전 실행과 Ollama 버전이 다릅니다(%s → %s). 짝 비교가 섞이지 않게 다른 --out 폴더를 쓰세요."
                         % (before["ollamaVersion"], ollama_version))
            # 같은 과제 id의 내용(사례·요구사항)이 달라졌으면 같은 폴더에 섞지 않는다.
            if "taskDigests" not in before:
                print("주의: 이전 실행의 과제 폴더 내용이 기록돼 있지 않아 같은지 확인 불가.", file=sys.stderr)
            else:
                moved = sorted(task for task, digest in fixed["taskDigests"].items()
                               if before["taskDigests"].get(task, digest) != digest)
                if moved:
                    sys.exit("이 폴더의 이전 실행과 과제 내용이 다릅니다(%s). 과제 버전이 섞이지 않게 다른 --out 폴더를 쓰세요."
                             % ", ".join(moved))
                fixed["taskDigests"] = {**before["taskDigests"], **fixed["taskDigests"]}
            # 실행 범위: 달라도 되지만(조건을 나눠 돌리는 경우) 무엇이 달라졌는지 알리고, 예상 실행 목록은 합쳐서 남긴다.
            for name, title in (("tasks", "과제 목록"), ("evidence", "근거 설정"), ("selfCheck", "흐름 설정"), ("ollamaUrl", "모델 서버 주소")):
                if name not in before:
                    print("주의: 이전 실행의 %s이(가) 기록돼 있지 않아 대조할 수 없습니다(확인 불가)." % title, file=sys.stderr)
                elif before[name] != fixed[name]:
                    print("알림: 이전 실행과 %s이(가) 다릅니다. 예상 실행 목록에 이번 조합을 더합니다." % title, file=sys.stderr)
            changed = [name for name in ("commit", "models", "seeds", "runtime", "freshModel", "temperature", "policyVersion")
                       if before.get(name, False if name == "freshModel" else "1" if name == "policyVersion" else None)
                       != fixed[name]]
            if changed:
                sys.exit("이 폴더의 이전 실행과 조건이 다릅니다(%s). 짝 비교가 섞이지 않게 다른 --out 폴더를 쓰세요."
                         % ", ".join(changed))
        union = list(dict.fromkeys(list(earlier_plan) + plan))
        fixed["plan"] = [list(item) for item in union]
        fixed["invocations"] = history + [invocation]
        conditions_file.write_text(json.dumps(fixed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        class_path = args.classpath or classpath()
        done = {key(run) for run in read_runs(runs_file) if counted(run)}
        # 같은 과제, 같은 시드의 흐름들을 이어서 돌린다.
        work = [(model, evidence, task, seed, self_check) for model in models for task in tasks for seed in seeds
                for evidence in evidence_options for self_check in self_check_options]
        todo = [item for item in work if (variant(item[0], item[4]), item[1], item[2], str(item[3])) not in done]
        print("실행할 조건 %d개 (이미 끝난 %d개는 건너뜀)" % (len(todo), len(work) - len(todo)), file=sys.stderr)
        with runs_file.open("a", encoding="utf-8") as handle:
            for number, (model, evidence, task, seed, self_check) in enumerate(todo, 1):
                if args.dev_events:
                    emit_live("start", number=number, total=len(todo), model=model, task=task, seed=seed,
                              flow=self_check or "off", temperature=args.temperature or 0, evidence=evidence)
                record = run_one(args, class_path, model, task, seed, out / "coding-runs", fixed, self_check, evidence)
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
                if args.dev_events:
                    emit_live("finish", status=record["status"], seconds=record["seconds"],
                              error="실행 오류" if record["status"] == "RUN_ERROR" else None)
                print("[%d/%d] %s · %s · 시드 %d → %s (%.0f초)" % (
                    number, len(todo), variant(model, self_check), task, seed, path(record), record["seconds"]),
                    file=sys.stderr)
        if model_conditions(args.ollama_url, models)[0] != digests:
            print("주의: 실행하는 동안 모델 digest가 바뀌었습니다. 이 결과는 짝 비교에 쓰면 안 됩니다.", file=sys.stderr)

    runs = read_runs(runs_file)
    if not runs:
        sys.exit("집계할 실행이 없습니다: %s" % runs_file)
    recorded = json.loads((out / "conditions.json").read_text(encoding="utf-8")) if (out / "conditions.json").is_file() else None
    plan, plan_source = planned_from(recorded)
    summary, latest, conditions = summarize(runs, plan, plan_source)
    target = out
    if args.summary_out:
        if not args.summarize_only:
            sys.exit("--summary-out은 --summarize-only와 함께 씁니다.")
        target = Path(args.summary_out).resolve()
        if target == out or out in target.parents:
            sys.exit("--summary-out은 --out 폴더 밖이어야 합니다(원본을 읽기만 하기 위해서입니다).")
        target.mkdir(parents=True, exist_ok=True)
    (target / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (target / "summary.md").write_text(markdown(summary, latest, conditions), encoding="utf-8")
    print("결과: %s" % (target / "summary.md"), file=sys.stderr)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글을 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
