#!/usr/bin/env python3
"""과제 × 모델 × 근거 유무로 코딩 과제를 돌리고 통과율 표를 만든다. 표준 라이브러리만 쓴다.

  python3 scripts/experiments/run-matrix.py --models qwen2.5 --out experiments/first
  python3 scripts/experiments/run-matrix.py --models qwen2.5 --seeds 11,222,3333 --out experiments/third
  python3 scripts/experiments/run-matrix.py --summarize-only --out experiments/first

실행 하나는 서버 없이 도는 명령줄 실행기(CodingRunCli)를 한 번 부르는 것이다. 판정, 실패 전달, 재시도, 증적은
평소와 같다. 결과는 <out>/runs.jsonl에 한 줄씩 쌓이고, 끝나면 <out>/summary.md와 summary.json을 쓴다.

- 중간에 멈춰도 같은 명령을 다시 돌리면 이미 끝난 조건은 건너뛴다.
- "환경 문제로 검증 불가"는 모델의 성적이 아니므로 통과율의 분모에서 빼고, 다시 돌릴 때 재시도한다.
- 규칙 위반은 분모에 넣되 둘로 나눠 센다. 형식 위반(응답 모양 때문에 답안이 실행되지 못함)과
  연산 제한 위반(허용되지 않은 연산을 씀)이다. 형식 위반을 뺀 "실행된 답안 중 통과"도 함께 낸다.
- 재시도 효과는 따로 돌리지 않는다. 실행 한 번에 1차 결과와 최종 결과가 함께 남으므로 둘을 비교한다.
- 반복은 --seeds로 한다. 과제마다 같은 시드로 근거 없음 1회와 있음 1회를 이어서 돌려 짝을 만든다.
  온도는 0으로 고정이고, 시드는 모델 요청의 options.seed로 나간다. 실제로 나간 값은 실행 폴더의
  model-requests.json에서 다시 읽어 기록한다.
- 시작할 때 커밋, 모델 digest, 시드를 <out>/conditions.json에 적는다. 같은 폴더에 이어서 돌릴 때 이 값이
  달라졌으면 멈춘다. 짝 비교의 양쪽이 같은 조건에서 나오게 하기 위해서다.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PASS_STATUSES = ("PASS_FIRST_TRY", "PASS_AFTER_FIX")
CELL = {"PASS_FIRST_TRY": "1차 통과", "PASS_AFTER_FIX": "수정 후 통과", "FAIL_AFTER_RETRY": "실패",
        "RULE_VIOLATION": "규칙 위반", "format": "형식 위반", "operation": "연산 제한 위반", "ENV_UNVERIFIABLE": "환경 문제", "RUN_ERROR": "실행 오류"}


def parse_arguments():
    parser = argparse.ArgumentParser(description="코딩 과제 실험 실행과 집계")
    parser.add_argument("--out", required=True, help="결과 폴더 (예: experiments/first)")
    parser.add_argument("--models", default="", help="쉼표로 구분한 Ollama 모델 이름")
    parser.add_argument("--tasks", default="", help="쉼표로 구분한 과제 id. 비우면 전체")
    parser.add_argument("--evidence", choices=("both", "on", "off"), default="both", help="근거 조건 (기본 both)")
    parser.add_argument("--self-check", default="off",
                        help="자체 검증 조건을 쉼표로 구분해 적는다: off(기존 흐름), basic(실행 결과만 주고 다시 받음), "
                             "guided(나아졌는지 비교, 나빠진 수정 버림, 예외 줄, 사례 값 베끼기 차단), "
                             "diagnose(guided + 고치기 전에 원인 쓰기), retry3(자체 검증 없이 기존 흐름의 재시도만 3회. 숫자는 바꿀 수 있다). "
                             "예: off,retry3,basic (기본 off)")
    parser.add_argument("--self-check-fixes", type=int, default=3, help="자체 검증에서 고칠 수 있는 최대 횟수 (기본 3)")
    parser.add_argument("--fresh-model", action="store_true",
                        help="모델 요청마다 모델을 내렸다가 다시 올린다. 직전 요청에 따라 응답이 달라지는 영향을 없앤다")
    parser.add_argument("--temperature", type=float, default=0.0,
                        help="모델 요청의 온도 (기본 0). 0에서는 시드를 바꿔도 응답이 같다. 조건 비교 실험은 0으로 두고, "
                             "서로 다른 답안을 모을 때만 올린다")
    parser.add_argument("--seeds", default="42", help="쉼표로 구분한 서로 다른 정수 시드 (기본 42)")
    parser.add_argument("--runtime", choices=("docker", "local"), default="docker",
                        help="판정 환경. local은 격리되지 않는 개발용이라 결과를 근거로 쓰면 안 된다")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"))
    parser.add_argument("--tasks-dir", default=str(ROOT / "coding-tasks"))
    parser.add_argument("--evidence-dir", default=str(ROOT / "coding-evidence"))
    parser.add_argument("--classpath", default="", help="비우면 gradle에서 얻는다")
    parser.add_argument("--run-timeout", type=int, default=1800, help="실행 하나의 제한 시간(초)")
    parser.add_argument("--summarize-only", action="store_true", help="새로 돌리지 않고 runs.jsonl만 집계")
    return parser.parse_args()


def classpath():
    wrapper = str(ROOT / ("gradlew.bat" if os.name == "nt" else "gradlew"))
    done = subprocess.run([wrapper, "-q", "codingClasspath"], cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    for line in done.stdout.splitlines():
        if line.startswith("CODING_CLASSPATH="):
            return line[len("CODING_CLASSPATH="):]
    sys.exit("gradle에서 클래스패스를 얻지 못했습니다:\n" + done.stdout + done.stderr)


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


def retries_of(mode):
    """"retry3"처럼 적은 조건의 재시도 횟수. 그런 조건이 아니면 None."""
    found = re.fullmatch(r"retry([1-9][0-9]?)", str(mode or ""))
    return int(found.group(1)) if found else None


def variant(model, mode):
    """기존 흐름과 다른 조건은 표에서 따로 보이도록 모델 이름 뒤에 방식을 붙인다."""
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


def model_conditions(ollama_url, models):
    """모델 이름을 Ollama가 가진 digest로 바꾼다. 못 찾으면 멈춘다(어떤 모델로 돌렸는지 남길 수 없으므로)."""
    base = ollama_url.rstrip("/")
    try:
        tags = fetch_json(base + "/api/tags").get("models", [])
        version = fetch_json(base + "/api/version").get("version", "")
    except (OSError, ValueError) as error:
        sys.exit("Ollama에 연결하지 못했습니다(%s): %s" % (base, error))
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
        return sorted({request["options"]["seed"] for request in sent.get("requests", [])})
    except (OSError, ValueError, KeyError, TypeError):
        return None


def run_one(args, class_path, model, evidence, task, seed, runs_dir, fixed, self_check):
    command = ["java", "-cp", class_path, "com.example.olca.coding.cli.CodingRunCli", "--task", task,
               "--model", model, "--seed", str(seed), "--ollama-url", args.ollama_url,
               "--runtime", args.runtime, "--quiet",
               "--root", str(ROOT), "--tasks-dir", args.tasks_dir, "--runs-dir", str(runs_dir),
               "--evidence-dir", args.evidence_dir]
    if not evidence:
        command.append("--no-evidence")
    if retries_of(self_check):
        command += ["--retries", str(retries_of(self_check))]
    elif self_check:
        command += ["--self-check", "--self-check-mode", self_check,
                    "--self-check-fixes", str(args.self_check_fixes)]
    if args.fresh_model:
        command.append("--fresh-model")
    if args.temperature:
        command += ["--temperature", repr(args.temperature)]
    record = {"model": model, "evidence": evidence, "taskId": task, "seed": seed, "runtime": args.runtime,
              "temperature": args.temperature or 0, "commit": fixed["commit"], "modelDigest": fixed["models"][model],
              "selfCheck": self_check or False, "freshModel": bool(args.fresh_model)}
    started = time.time()
    try:
        done = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=args.run_timeout)
        lines = [line for line in done.stdout.decode("utf-8", errors="replace").splitlines() if line.startswith("{")]
        if done.returncode != 0 or not lines:
            raise RuntimeError(done.stderr.decode("utf-8", errors="replace").strip()[-500:] or "결과가 없습니다.")
        result = json.loads(lines[-1])
    except (subprocess.TimeoutExpired, RuntimeError, ValueError, OSError) as error:
        record.update(status="RUN_ERROR", detail=str(error))
    else:
        attempts = result.get("attempts") or []
        first = attempts[0] if attempts else {}
        record.update(
            status=result["status"], runId=result["runId"], detail=result.get("detail"),
            evidenceCount=result.get("evidenceCount", 0), attempts=len(attempts),
            firstOutcome=first.get("outcome"), firstPublicFailed=first.get("publicFailed", 0),
            firstHoldoutFailed=first.get("holdoutFailed", 0),
            hardcodingSuspected=any(attempt.get("hardcodingSuspected") for attempt in attempts),
            repeatedAnswer=any(attempt.get("repeatedPreviousAnswer") for attempt in attempts),
            outcomes=[attempt.get("outcome") for attempt in attempts],
            lastPublicFailed=attempts[-1].get("publicFailed", 0) if attempts else 0,
            lastHoldoutFailed=attempts[-1].get("holdoutFailed", 0) if attempts else 0,
            judgeImages=sorted({attempt["imageId"] for attempt in attempts if attempt.get("imageId")}),
            sentSeeds=sent_seeds(result.get("runDirectory", "")))
    record["seconds"] = round(time.time() - started, 1)
    return record


def counted(run):
    """모델의 성적으로 셀 수 있는 실행인지. 환경 문제와 실행 오류는 뺀다."""
    return run["status"] not in ("ENV_UNVERIFIABLE", "RUN_ERROR")


def violation_kind(run):
    """규칙 위반을 형식 문제와 연산 제한으로 나눈다. 규칙 위반이 아니면 None."""
    if run["status"] != "RULE_VIOLATION":
        return None
    return "operation" if "Unsupported answer operation" in str(run.get("detail") or "") else "format"


PATHS = ("1차 통과", "형식 오류 후 통과", "고쳐서 통과", "같은 본문 반복 후 실패", "고쳤지만 실패",
         "형식 오류 후 실패", "형식 오류만 반복", "규칙 위반", "연산 제한 위반", "공개 사례만 통과")


def path(run):
    """실행 하나가 어떤 길로 끝났는지. "고쳐서 통과"는 판정 실패 뒤 본문을 고쳐 비공개 사례까지 통과한 것이다."""
    status, outcomes = run["status"], run.get("outcomes") or []
    first = outcomes[0] if outcomes else run.get("firstOutcome")
    if status == "PASS_FIRST_TRY":
        return "1차 통과"
    if status == "PASS_AFTER_FIX":
        return "형식 오류 후 통과" if first == "FORMAT_ERROR" else "고쳐서 통과"
    if status == "FAIL_AFTER_RETRY":
        if run.get("lastPublicFailed") == 0 and run.get("lastHoldoutFailed", 0) > 0:
            return "공개 사례만 통과"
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


def summarize(runs):
    latest = {}
    for run in runs:  # 같은 조건이 여러 번 기록됐으면 마지막 것만 쓴다(환경 문제 뒤 재실행).
        latest[key(run)] = run
    runs = list(latest.values())
    conditions = sorted({(run["model"], run["evidence"]) for run in runs}, key=lambda c: (c[0], not c[1]))
    tasks = sorted({run["taskId"] for run in runs})

    def stats(selected):
        judged = [run for run in selected if counted(run)]
        count = lambda test: sum(1 for run in judged if test(run))
        return {
            "runs": len(selected), "judged": len(judged),
            "firstTryPass": count(lambda run: run["status"] == "PASS_FIRST_TRY"),
            "passAfterFix": count(lambda run: run["status"] == "PASS_AFTER_FIX"),
            "finalPass": count(lambda run: run["status"] in PASS_STATUSES),
            "failAfterRetry": count(lambda run: run["status"] == "FAIL_AFTER_RETRY"),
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
                         "seeds": sorted({str(seed_of(run)) for run in runs}), "runtimes": distinct("runtime"),
                         "temperatures": sorted({float(run.get("temperature") or 0) for run in runs}),
                         "judgeImages": distinct("judgeImages"),
                         "seedMismatches": sum(1 for run in runs if run.get("sentSeeds") not in (None, [])
                                               and run["sentSeeds"] != [run.get("seed")])},
               "completion": {"runs": len(runs), "judged": len(runs) - len(excluded), "excluded": len(excluded)}}
    for model, evidence in conditions:
        selected = [run for run in runs if run["model"] == model and run["evidence"] == evidence]
        entry = {"model": model, "evidence": evidence, "all": stats(selected)}
        entry["paths"] = {name: sum(1 for run in selected if counted(run) and path(run) == name) for name in PATHS}
        for seed in sorted({str(seed_of(run)) for run in selected}):
            summary["seeds"].append({"model": model, "evidence": evidence, "seed": seed, **stats(
                [run for run in selected if str(seed_of(run)) == seed])})
        for name in sorted({language(run["taskId"]) for run in selected}):
            entry[name] = stats([run for run in selected if language(run["taskId"]) == name])
        summary["conditions"].append(entry)

    # 같은 모델, 같은 과제, 같은 시드에서 근거 있음과 없음을 짝지어 비교한다.
    for model in sorted({run["model"] for run in runs}):
        pair_key = lambda r: (r["taskId"], str(seed_of(r)))
        with_evidence = {pair_key(r): r for r in runs if r["model"] == model and r["evidence"]}
        without = {pair_key(r): r for r in runs if r["model"] == model and not r["evidence"]}
        shared = [k for k in with_evidence if k in without and counted(with_evidence[k]) and counted(without[k])]
        if not shared:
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
            "model": model, "pairs": len(shared),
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
            chosen = [r for r in runs if r["baseModel"] == base and r["evidence"] == evidence and counted(r)]
            present = {mode_of(r) for r in chosen}
            retry_modes = sorted((m for m in present if retries_of(m)), key=retries_of)
            checks = [m for m in SELF_CHECK_MODES if m in present]
            # 기존 흐름(재시도 1회)과 짝짓고, 재시도 횟수를 늘린 조건이 있으면 자체 검증을 그것과도 짝짓는다.
            for reference, mode in ([(None, m) for m in retry_modes + checks]
                                    + [(r, m) for r in retry_modes for m in checks]):
                checked = {cell(r): r for r in chosen if mode_of(r) == mode}
                plain = {cell(r): r for r in chosen if mode_of(r) == reference}
                shared = sorted(k for k in checked if k in plain)
                if not shared:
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
                    "pairs": len(shared), "firstTry": tally(first),
                    "final": tally(passed),
                    "gained": [k[0] for k in shared if passed(checked[k]) and not passed(plain[k])],
                    "lost": [k[0] for k in shared if passed(plain[k]) and not passed(checked[k])]})
    return summary, runs, conditions


def markdown(summary, runs, conditions):
    label = lambda evidence: "근거 있음" if evidence else "근거 없음"
    lines = ["# 코딩 과제 실험 결과", "",
             "\"1차 통과\"와 \"최종 통과\"의 분모는 환경 문제와 실행 오류(마지막 열)를 뺀 전체 실행입니다. 규칙 위반도 분모에 들어갑니다.",
             "\"1차 통과\"는 재시도 없이 통과한 비율, \"최종 통과\"는 고친 뒤까지 포함한 비율입니다. 기존 흐름은 한 번, 자체 검증은 정해진 수정 횟수(기본 3번)까지 고칩니다.",
             "\"형식 위반\"은 고정 선언을 바꾸거나 경계 표시를 없애 즉시 중단된 실행, \"연산 제한 위반\"은 허용되지 않은 연산을 써서 그대로 끝난 실행입니다.",
             "자체 검증에서는 연산이 차단돼도 고칠 기회가 있어 여기에 들어가지 않습니다. 차단된 시도가 있었던 실행은 \"답안이 어디까지 갔는지\" 표에서 셉니다.",
             "재시도로 넘어간 형식 오류는 \"형식 위반\"에 들어가지 않습니다. 아래 \"답안이 어디까지 갔는지\" 표에서 따로 셉니다.",
             "\"실행된 답안 중 통과\"는 형식 위반으로 즉시 중단된 실행만 분모에서 뺀 최종 통과율입니다. 형식 오류나 연산 차단만 반복해 테스트가 한 번도 돌지 않은 실행은 분모에 남습니다.",
             "테스트가 한 번이라도 돈 실행만 분모로 한 값은 \"답안이 어디까지 갔는지\" 표의 \"테스트가 돈 실행 중 통과\"입니다.",
             "\"재시도에서 같은 답\"은 실패 내용을 받고도 이전과 같은 본문을 다시 낸 실행 수입니다.", ""]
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
                  completion["runs"], completion["judged"], completion["excluded"])]
    if completion.get("planned") is not None:
        lines.append("- 계획한 실행 %d회 중 아직 기록이 없는 실행 %d회" % (completion["planned"], completion["missing"]))
    if len(setup["commits"]) > 1 or len(setup["modelDigests"]) > len({run["model"] for run in runs}):
        lines.append("- **주의: 커밋이나 모델 digest가 실행마다 다릅니다. 짝 비교의 조건이 같지 않습니다.**")
    if setup["seedMismatches"]:
        lines.append("- **주의: 설정한 시드와 모델에 실제로 나간 시드가 다른 실행이 %d회 있습니다.**" % setup["seedMismatches"])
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
    lines += ["", "## 실행이 끝난 길", "",
              "\"형식 오류 후 통과\"는 1차 응답이 형식 오류라 실행되지 않았고 재시도에서 통과한 실행입니다.",
              "\"고쳐서 통과\"는 1차가 판정에서 실패한 뒤 본문을 고쳐 비공개 사례까지 통과한 실행입니다.",
              "\"같은 본문 반복 후 실패\"는 실패 내용을 받고도 같은 본문을 다시 보내 실패한 실행입니다.", "",
              "| 모델 | 근거 | " + " | ".join(PATHS) + " |", "|---|---|" + "---|" * len(PATHS)]
    for entry in summary["conditions"]:
        lines.append("| %s | %s | %s |" % (entry["model"], label(entry["evidence"]),
                                         " | ".join(str(entry["paths"][name]) for name in PATHS)))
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
            lines += ["### %s (짝 %d개)" % (pair["model"], pair["pairs"]), "",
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
            lines += ["", "근거 예제가 실제로 들어간 짝 %d개만 보면(최종 통과): 둘 다 통과 %d, 근거 있을 때만 %d, 근거 없을 때만 %d, 둘 다 실패 %d" % (
                d["pairs"], d["final"]["both"], d["final"]["onlyWith"], d["final"]["onlyWithout"], d["final"]["neither"]), ""]
    if summary["selfCheckPairs"]:
        lines += ["", "## 자체 검증 있음과 없음 비교", "",
                  "같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 \"비교 대상\" 조건과 짝지었습니다. 자체 검증은 제출 전에 "
                  "답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.",
                  "\"재시도 N회\"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 "
                  "자체 검증을 이 조건과 짝지은 줄이 \"더 많이 고쳐서\"가 아닌 차이를 보여 줍니다.",
                  "\"+방향\"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, \"+원인\"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.", "",
                  "| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for item in summary["selfCheckPairs"]:
            for title, name in (("1차 통과", "firstTry"), ("최종 통과", "final")):
                t = item[name]
                lines.append("| %s | %s | %s | %d | %s | %d | %d | %d | %d |" % (
                    item["model"], item.get("against", ""), label(item["evidence"]), item["pairs"], title, t["both"], t["onlyWith"],
                    t["onlyWithout"], t["neither"]))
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
        evidence_options = {"both": [False, True], "on": [True], "off": [False]}[args.evidence]
        if True in evidence_options and not any(Path(args.evidence_dir).glob("*.jsonl")):
            sys.exit("근거 자료가 없습니다(%s). 먼저 bash scripts/evidence/build-evidence.sh 를 돌리거나 "
                     "--evidence off 로 실행하세요." % args.evidence_dir)
        check_bash()
        digests, ollama_version = model_conditions(args.ollama_url, models)
        commit, dirty = commit_conditions()
        if dirty:
            print("주의: 커밋되지 않은 변경이 있습니다. 기록되는 커밋과 실제 코드가 다를 수 있습니다.", file=sys.stderr)
        fixed = {"commit": commit, "uncommittedChanges": dirty, "models": digests, "ollamaVersion": ollama_version,
                 "seeds": seeds, "temperature": args.temperature or 0, "runtime": args.runtime, "tasks": tasks,
                 "evidence": args.evidence, "selfCheck": args.self_check, "selfCheckFixes": args.self_check_fixes,
                 "freshModel": args.fresh_model}
        conditions_file = out / "conditions.json"
        if conditions_file.is_file():
            before = json.loads(conditions_file.read_text(encoding="utf-8"))
            changed = [name for name in ("commit", "models", "seeds", "runtime", "selfCheckFixes", "freshModel", "temperature")
                       if before.get(name, fixed[name] if name == "selfCheckFixes" else False if name == "freshModel"
                                     else None) != fixed[name]]
            if changed:
                sys.exit("이 폴더의 이전 실행과 조건이 다릅니다(%s). 짝 비교가 섞이지 않게 다른 --out 폴더를 쓰세요."
                         % ", ".join(changed))
        conditions_file.write_text(json.dumps(fixed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        class_path = args.classpath or classpath()
        done = {key(run) for run in read_runs(runs_file) if counted(run)}
        # 같은 과제, 같은 시드의 근거 없음과 있음을 이어서 돌린다.
        named = {"on": ["basic"], "both": ["off", "basic"]}.get(args.self_check)
        chosen_modes = named or [mode.strip() for mode in args.self_check.split(",") if mode.strip()]
        if not chosen_modes or any(mode not in ("off",) + SELF_CHECK_MODES and not retries_of(mode)
                                      for mode in chosen_modes):
            sys.exit("--self-check에는 off, retry3(기존 흐름에 재시도 3회), basic, guided, diagnose를 쉼표로 구분해 적습니다.")
        self_check_options = [None if mode == "off" else mode for mode in dict.fromkeys(chosen_modes)]
        plan = [(model, evidence, task, seed, self_check) for model in models for task in tasks for seed in seeds
                for evidence in evidence_options for self_check in self_check_options]
        todo = [item for item in plan if (variant(item[0], item[4]), item[1], item[2], str(item[3])) not in done]
        print("실행할 조건 %d개 (이미 끝난 %d개는 건너뜀)" % (len(todo), len(plan) - len(todo)), file=sys.stderr)
        with runs_file.open("a", encoding="utf-8") as handle:
            for number, (model, evidence, task, seed, self_check) in enumerate(todo, 1):
                record = run_one(args, class_path, model, evidence, task, seed, out / "coding-runs", fixed, self_check)
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
                print("[%d/%d] %s · %s · 시드 %d · %s → %s (%.0f초)" % (
                    number, len(todo), variant(model, self_check), task, seed, "근거 있음" if evidence else "근거 없음",
                    path(record), record["seconds"]), file=sys.stderr)
        if model_conditions(args.ollama_url, models)[0] != digests:
            print("주의: 실행하는 동안 모델 digest가 바뀌었습니다. 이 결과는 짝 비교에 쓰면 안 됩니다.", file=sys.stderr)

    runs = read_runs(runs_file)
    if not runs:
        sys.exit("집계할 실행이 없습니다: %s" % runs_file)
    summary, latest, conditions = summarize(runs)
    if (out / "conditions.json").is_file():
        planned = json.loads((out / "conditions.json").read_text(encoding="utf-8"))
        per_task = {"both": 2, "on": 1, "off": 1}.get(planned.get("evidence"), 2)
        setting = {"on": "basic", "both": "off,basic"}.get(planned.get("selfCheck"), planned.get("selfCheck") or "off")
        per_task *= len({mode.strip() for mode in setting.split(",") if mode.strip()})
        total = len(planned.get("models", {})) * len(planned.get("tasks", [])) * len(planned.get("seeds", [])) * per_task
        summary["completion"].update(planned=total, missing=max(0, total - len(latest)))
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(markdown(summary, latest, conditions), encoding="utf-8")
    print("결과: %s" % (out / "summary.md"), file=sys.stderr)


if __name__ == "__main__":
    main()
