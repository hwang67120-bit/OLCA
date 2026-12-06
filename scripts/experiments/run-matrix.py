#!/usr/bin/env python3
"""과제 × 모델 × 근거 유무로 코딩 과제를 돌리고 통과율 표를 만든다. 표준 라이브러리만 쓴다.

  python3 scripts/experiments/run-matrix.py --models qwen2.5 --out experiments/first
  python3 scripts/experiments/run-matrix.py --summarize-only --out experiments/first

실행 하나는 서버 없이 도는 명령줄 실행기(CodingRunCli)를 한 번 부르는 것이다. 판정, 실패 전달, 재시도, 증적은
평소와 같다. 결과는 <out>/runs.jsonl에 한 줄씩 쌓이고, 끝나면 <out>/summary.md와 summary.json을 쓴다.

- 중간에 멈춰도 같은 명령을 다시 돌리면 이미 끝난 조건은 건너뛴다.
- "환경 문제로 검증 불가"는 모델의 성적이 아니므로 통과율의 분모에서 빼고, 다시 돌릴 때 재시도한다.
- 규칙 위반은 분모에 넣되 둘로 나눠 센다. 형식 위반(응답 모양 때문에 답안이 실행되지 못함)과
  연산 제한 위반(허용되지 않은 연산을 씀)이다. 형식 위반을 뺀 "실행된 답안 중 통과"도 함께 낸다.
- 재시도 효과는 따로 돌리지 않는다. 실행 한 번에 1차 결과와 최종 결과가 함께 남으므로 둘을 비교한다.
- 온도가 0이라 같은 조건을 반복해도 대체로 같은 답이 나온다. --repeats는 그 흔들림을 볼 때만 쓴다.
"""
import argparse
import json
import os
import subprocess
import sys
import time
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
    parser.add_argument("--repeats", type=int, default=1, help="조건마다 반복 횟수 (기본 1)")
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


def read_runs(path):
    if not path.is_file():
        return []
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def key(run):
    return (run["model"], run["evidence"], run["taskId"], run["repeat"])


def run_one(args, class_path, model, evidence, task, repeat, runs_dir):
    command = ["java", "-cp", class_path, "com.example.olca.coding.cli.CodingRunCli", "--task", task,
               "--model", model, "--ollama-url", args.ollama_url, "--runtime", args.runtime, "--quiet",
               "--root", str(ROOT), "--tasks-dir", args.tasks_dir, "--runs-dir", str(runs_dir),
               "--evidence-dir", args.evidence_dir]
    if not evidence:
        command.append("--no-evidence")
    record = {"model": model, "evidence": evidence, "taskId": task, "repeat": repeat, "runtime": args.runtime}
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
            outcomes=[attempt.get("outcome") for attempt in attempts])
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
            "notCounted": len(selected) - len(judged),
        }

    summary = {"conditions": [], "tasks": tasks, "pairs": []}
    for model, evidence in conditions:
        selected = [run for run in runs if run["model"] == model and run["evidence"] == evidence]
        entry = {"model": model, "evidence": evidence, "all": stats(selected)}
        for name in sorted({language(run["taskId"]) for run in selected}):
            entry[name] = stats([run for run in selected if language(run["taskId"]) == name])
        summary["conditions"].append(entry)

    # 같은 모델, 같은 과제, 같은 반복 번호에서 근거 있음과 없음을 짝지어 비교한다.
    for model in sorted({run["model"] for run in runs}):
        with_evidence = {(r["taskId"], r["repeat"]): r for r in runs if r["model"] == model and r["evidence"]}
        without = {(r["taskId"], r["repeat"]): r for r in runs if r["model"] == model and not r["evidence"]}
        shared = [k for k in with_evidence if k in without and counted(with_evidence[k]) and counted(without[k])]
        if not shared:
            continue
        passed = lambda run: run["status"] in PASS_STATUSES
        first = lambda run: run["status"] == "PASS_FIRST_TRY"
        summary["pairs"].append({
            "model": model, "pairs": len(shared),
            "firstTryGained": sorted(k[0] for k in shared if first(with_evidence[k]) and not first(without[k])),
            "firstTryLost": sorted(k[0] for k in shared if first(without[k]) and not first(with_evidence[k])),
            "finalGained": sorted(k[0] for k in shared if passed(with_evidence[k]) and not passed(without[k])),
            "finalLost": sorted(k[0] for k in shared if passed(without[k]) and not passed(with_evidence[k])),
        })
    return summary, runs, conditions


def markdown(summary, runs, conditions):
    label = lambda evidence: "근거 있음" if evidence else "근거 없음"
    lines = ["# 코딩 과제 실험 결과", "",
             "\"1차 통과\"와 \"최종 통과\"의 분모는 환경 문제와 실행 오류(마지막 열)를 뺀 전체 실행입니다. 규칙 위반도 분모에 들어갑니다.",
             "\"1차 통과\"는 재시도 없이 통과한 비율, \"최종 통과\"는 한 번 고친 뒤까지 포함한 비율입니다.",
             "\"형식 위반\"은 응답 모양 때문에 답안이 실행되기 전에 멈춘 실행, \"연산 제한 위반\"은 허용되지 않은 연산을 쓴 실행입니다.",
             "\"실행된 답안 중 통과\"는 형식 위반을 분모에서 뺀 최종 통과율로, 응답 형식과 풀이 능력을 따로 보기 위한 값입니다.",
             "\"재시도에서 같은 답\"은 실패 내용을 받고도 이전과 같은 본문을 다시 낸 실행 수입니다.", ""]
    if any(run["runtime"] != "docker" for run in runs):
        lines += ["**주의: 격리되지 않은 판정 환경(local)에서 돌린 실행이 들어 있습니다. 근거 자료로 쓰면 안 됩니다.**", ""]
    lines += ["## 조건별 요약", "",
              "| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for entry in summary["conditions"]:
        for scope in ["all"] + sorted(name for name in entry if name not in ("model", "evidence", "all")):
            s = entry[scope]
            lines.append("| %s | %s | %s | %s | %s | %s | %d | %d | %d | %d | %d | %d | %d | %d |" % (
                entry["model"], label(entry["evidence"]), "전체" if scope == "all" else scope,
                rate(s["firstTryPass"], s["judged"]), rate(s["finalPass"], s["judged"]),
                rate(s["finalPass"], s["judged"] - s["formatViolation"]), s["passAfterFix"], s["failAfterRetry"],
                s["repeatedAnswer"],                s["formatViolation"], s["operationViolation"], s["hardcodingSuspected"], s["withEvidence"],
                s["notCounted"]))
    if summary["pairs"]:
        lines += ["", "## 근거 있음과 없음 비교", "",
                  "같은 모델, 같은 과제에서 두 조건이 모두 판정까지 간 경우만 짝지었습니다.", ""]
        for pair in summary["pairs"]:
            names = lambda tasks: ", ".join(tasks) if tasks else "없음"
            lines += ["### %s (짝 %d개)" % (pair["model"], pair["pairs"]), "",
                      "- 근거를 넣어 1차 통과로 바뀐 과제 %d개: %s" % (len(pair["firstTryGained"]), names(pair["firstTryGained"])),
                      "- 근거를 넣어 1차 통과를 잃은 과제 %d개: %s" % (len(pair["firstTryLost"]), names(pair["firstTryLost"])),
                      "- 근거를 넣어 최종 통과로 바뀐 과제 %d개: %s" % (len(pair["finalGained"]), names(pair["finalGained"])),
                      "- 근거를 넣어 최종 통과를 잃은 과제 %d개: %s" % (len(pair["finalLost"]), names(pair["finalLost"])), ""]
    lines += ["", "## 과제별 결과", "",
              "| 과제 | " + " | ".join("%s · %s" % (model, label(evidence)) for model, evidence in conditions) + " |",
              "|---|" + "---|" * len(conditions)]
    for task in summary["tasks"]:
        cells = []
        for model, evidence in conditions:
            found = sorted((run for run in runs if (run["model"], run["evidence"], run["taskId"]) == (model, evidence, task)),
                           key=lambda run: run["repeat"])
            cells.append(", ".join(CELL.get(violation_kind(run) or run["status"], run["status"]) for run in found) or "-")
        lines.append("| %s | %s |" % (task, " | ".join(cells)))
    violations = [run for run in runs if run["status"] in ("RULE_VIOLATION", "RUN_ERROR", "ENV_UNVERIFIABLE")]
    if violations:
        lines += ["", "## 규칙 위반, 환경 문제, 실행 오류의 사유", ""]
        for run in sorted(violations, key=key):
            lines.append("- %s · %s · %s · %s: %s" % (run["model"], label(run["evidence"]), run["taskId"],
                                                      CELL.get(run["status"], run["status"]),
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
        if args.repeats < 1:
            sys.exit("--repeats는 1 이상이어야 합니다.")
        tasks = task_ids(args.tasks_dir, args.tasks)
        evidence_options = {"both": [False, True], "on": [True], "off": [False]}[args.evidence]
        if True in evidence_options and not any(Path(args.evidence_dir).glob("*.jsonl")):
            sys.exit("근거 자료가 없습니다(%s). 먼저 bash scripts/evidence/build-evidence.sh 를 돌리거나 "
                     "--evidence off 로 실행하세요." % args.evidence_dir)
        class_path = args.classpath or classpath()
        done = {key(run) for run in read_runs(runs_file) if counted(run)}
        plan = [(model, evidence, task, repeat) for model in models for evidence in evidence_options
                for task in tasks for repeat in range(1, args.repeats + 1)]
        todo = [item for item in plan if item not in done]
        print("실행할 조건 %d개 (이미 끝난 %d개는 건너뜀)" % (len(todo), len(plan) - len(todo)), file=sys.stderr)
        with runs_file.open("a", encoding="utf-8") as handle:
            for number, (model, evidence, task, repeat) in enumerate(todo, 1):
                record = run_one(args, class_path, model, evidence, task, repeat, out / "coding-runs")
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
                print("[%d/%d] %s · %s · %s → %s (%.0f초)" % (
                    number, len(todo), model, "근거 있음" if evidence else "근거 없음", task,
                    CELL.get(record["status"], record["status"]), record["seconds"]), file=sys.stderr)

    runs = read_runs(runs_file)
    if not runs:
        sys.exit("집계할 실행이 없습니다: %s" % runs_file)
    summary, latest, conditions = summarize(runs)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(markdown(summary, latest, conditions), encoding="utf-8")
    print("결과: %s" % (out / "summary.md"), file=sys.stderr)


if __name__ == "__main__":
    main()
