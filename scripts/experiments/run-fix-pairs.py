#!/usr/bin/env python3
"""같은 실패 답안을 guided와 diagnose에 넣어, 고치는 단계만 비교한다. 표준 라이브러리만 쓴다.

1차 답안을 새로 받지 않는다. 이전 실험의 실행 폴더에 남은 attempt-1/body.txt(실패 본문)와 feedback-1.txt(공개
피드백)를 그대로 가져와 두 조건에 넣고, 조건마다 한 번만 고치게 한 뒤 공개·비공개 사례 전체로 판정한다.
guided는 모델 요청 1회(수정), diagnose는 2회(원인 분석, 수정)다. 두 조건의 수정 요청은 원인 분석을 덧붙인
부분만 다르다.

순서는 세 단계이고, 원인 분석을 수정 결과보다 먼저 평가하게 되어 있다.

  1) 실행:  python3 scripts/experiments/run-fix-pairs.py run --source experiments/fifth --out experiments/sixth \\
                --model qwen2.5 --seed 101
     실행 결과는 화면에 내지 않는다. <out>/review/<과제>.md에 1차 본문·요구사항·공개 피드백·새 원인 분석만 모은다.
  2) 평가:  python3 scripts/experiments/run-fix-pairs.py judge --out experiments/sixth --task <과제> \\
                --verdict correct|partial|wrong --reason-file <근거 한 줄을 적은 UTF-8 파일>
     review 파일만 보고 적는다. 한 번 적은 평가는 바꿀 수 없다. correct=정확, partial=부분 정확, wrong=틀림.
     (--reason "..."도 되지만 명령줄의 한글이 깨지는 환경이 있다.)
  3) 집계:  python3 scripts/experiments/run-fix-pairs.py summary --out experiments/sixth
     분석을 받은 쌍의 평가가 모두 적힌 뒤에만 판단표(summary.md)를 만든다.

원본이 없거나, 두 조건에 들어간 본문·피드백의 해시가 원본과 다르면 그 쌍은 "확인 불가"로 남긴다.
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODES = ("guided", "diagnose")
VERDICTS = ("정확", "부분 정확", "틀림")
# 명령줄의 한글이 깨지는 환경(Windows 콘솔 등)이 있어 평가 값은 영문으로 받는다.
VERDICT_NAMES = {"correct": "정확", "partial": "부분 정확", "wrong": "틀림"}
UNKNOWN = "확인 불가"
ANALYSIS_MARK = "\n\n[고치기 전에 직접 쓴 원인 분석]\n"
# 5차 diagnose에서 실제로 원인 분석이 만들어진 실행들.
DEFAULT_RUNS = ("20261206T185400Z-java-unique-only-0433ed",
                "20261206T185617Z-python-dedupe-first-occurrence-f79699",
                "20261206T190109Z-python-most-frequent-75410c",
                "20261206T190208Z-python-prefix-max-2e02ca",
                "20261206T190617Z-python-unique-only-87df33")


def matrix():
    spec = importlib.util.spec_from_file_location("run_matrix", Path(__file__).with_name("run-matrix.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path, fallback=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return None


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source_of(source_root, run_id):
    """원본 실행에서 가져올 것과 그 해시. 없으면 이유를 적어 돌려준다."""
    directory = Path(source_root) / "coding-runs" / run_id
    body, feedback = directory / "attempt-1" / "body.txt", directory / "feedback-1.txt"
    result = read_json(directory / "result.json", {})
    task = result.get("taskId") or "-".join(run_id.split("-")[1:-1])
    entry = {"sourceRunId": run_id, "taskId": task, "sourceDirectory": str(directory)}
    if not body.is_file() or not feedback.is_file():
        entry["unverifiable"] = "원본 실행의 attempt-1/body.txt 또는 feedback-1.txt가 없습니다."
        return entry
    first = (result.get("attempts") or [{}])[0]
    entry.update(bodySha256=sha256(body), feedbackSha256=sha256(feedback),
                 firstOutcome=first.get("outcome"), firstPublicFailed=first.get("publicFailed"),
                 firstHoldoutFailed=first.get("holdoutFailed"))
    return entry


def run_mode(args, class_path, pair, mode, runs_dir):
    command = ["java", "-cp", class_path, "com.example.olca.coding.cli.CodingRunCli", "--task", pair["taskId"],
               "--model", args.model, "--seed", str(args.seed), "--ollama-url", args.ollama_url,
               "--runtime", args.runtime, "--quiet", "--no-evidence",
               "--fix-from", pair["sourceDirectory"], "--self-check-mode", mode,
               "--root", str(ROOT), "--tasks-dir", args.tasks_dir, "--runs-dir", str(runs_dir)]
    if args.fresh_model:
        command.append("--fresh-model")
    try:
        done = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=args.run_timeout)
        lines = [line for line in done.stdout.decode("utf-8", errors="replace").splitlines() if line.startswith("{")]
        if done.returncode != 0 or not lines:
            raise RuntimeError(done.stderr.decode("utf-8", errors="replace").strip()[-500:] or "결과가 없습니다.")
        result = json.loads(lines[-1])
    except (subprocess.TimeoutExpired, RuntimeError, ValueError, OSError) as error:
        return {"status": "RUN_ERROR", "detail": str(error)}
    directory = Path(result["runDirectory"])
    attempt = (result.get("attempts") or [{}])[-1]
    origin = read_json(directory / "fixed-start.json", {})
    sent = (read_json(directory / "model-requests.json", {}) or {}).get("requests", [])
    return {"status": result["status"], "runId": result["runId"], "runDirectory": str(directory),
            "detail": result.get("detail"), "outcome": attempt.get("outcome"),
            "publicFailed": attempt.get("publicFailed"), "holdoutFailed": attempt.get("holdoutFailed"),
            "sameBodyAsFirst": bool(attempt.get("repeatedPreviousAnswer")),
            "bodySha256": origin.get("bodySha256"), "feedbackSha256": origin.get("feedbackSha256"),
            "requests": len(sent), "requestPurposes": [request.get("purpose") for request in sent],
            "sentSeeds": sorted({request.get("options", {}).get("seed") for request in sent}, key=str)}


def finished(record):
    return bool(record) and record.get("status") not in ("RUN_ERROR", "ENV_UNVERIFIABLE")


def pair_problem(pair):
    """이 쌍을 비교에 쓸 수 없는 이유. 쓸 수 있으면 None."""
    if pair.get("unverifiable"):
        return pair["unverifiable"]
    for mode in MODES:
        record = pair.get(mode)
        if not finished(record):
            return "%s 실행이 끝나지 않았습니다(%s)." % (mode, (record or {}).get("status", "기록 없음"))
        if record.get("bodySha256") != pair["bodySha256"] or record.get("feedbackSha256") != pair["feedbackSha256"]:
            return "%s에 들어간 본문 또는 피드백의 해시가 원본과 다릅니다." % mode
    return None


def analysis_of(pair):
    record = pair.get("diagnose") or {}
    text = read_text(Path(record.get("runDirectory", "")) / "attempt-2" / "analysis.txt") if record.get("runDirectory") else None
    return text.strip() if text and text.strip() else None


def write_review(out, args_tasks_dir, pair):
    """원인 분석을 평가할 사람에게 보여 줄 것만 모은다. 수정 답안, 판정 결과, 비공개 사례는 넣지 않는다."""
    source = Path(pair["sourceDirectory"])
    analysis = analysis_of(pair)
    lines = ["# 원인 분석 평가용: " + pair["taskId"], "",
             "이 파일만 보고 평가를 적습니다. 수정 답안과 판정 결과는 평가를 적은 뒤에 봅니다.", "",
             "## 요구사항", "", (read_text(Path(args_tasks_dir) / pair["taskId"] / "task.md") or "(task.md 없음)").strip(), "",
             "## 1차 본문 (고정)", "", "```", (read_text(source / "attempt-1" / "body.txt") or "").rstrip("\n"), "```", "",
             "## 공개 피드백 (고정)", "", "```", (read_text(source / "feedback-1.txt") or "").rstrip("\n"), "```", "",
             "## 새 원인 분석 (diagnose)", ""]
    lines += ["```", analysis, "```"] if analysis else ["분석을 받지 못했습니다. 이 쌍의 원인 판정은 \"확인 불가\"로 기록됩니다."]
    lines += ["", "## 평가 기준", "",
              "- 정확: 실패 입력에서 어느 조건이나 연산이 어떻게 잘못된 결과를 만드는지 설명했다.",
              "- 부분 정확: 관련 줄이나 요구사항은 찾았지만 실패 과정 설명이 빠졌다.",
              "- 틀림: 코드 동작과 어긋나는 원인을 제시했다.", ""]
    review = Path(out) / "review"
    review.mkdir(parents=True, exist_ok=True)
    (review / (pair["taskId"] + ".md")).write_text("\n".join(lines), encoding="utf-8")


def command_run(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    helper = matrix()
    digests, version = helper.model_conditions(args.ollama_url, [args.model])
    commit, dirty = helper.commit_conditions()
    conditions = {"commit": commit, "uncommittedChanges": dirty, "models": digests, "ollamaVersion": version,
                  "seed": args.seed, "temperature": 0, "runtime": args.runtime, "evidence": "off",
                  "source": str(args.source), "fixesPerCondition": 1, "freshModel": args.fresh_model}
    saved = read_json(out / "conditions.json")
    if saved and (any(saved.get(name) != conditions[name] for name in ("commit", "models", "seed", "runtime"))
                  or bool(saved.get("freshModel")) != args.fresh_model):
        sys.exit("이 폴더는 다른 조건(커밋, 모델, 시드, 판정 환경, 모델 새로 올리기)으로 시작한 실험입니다. 다른 --out을 쓰세요.")
    write_json(out / "conditions.json", conditions)
    class_path = args.classpath or helper.classpath()
    run_ids = [run.strip() for run in args.runs.split(",") if run.strip()] if args.runs else list(DEFAULT_RUNS)
    pairs = {pair["sourceRunId"]: pair for pair in read_json(out / "pairs.json", [])}
    for run_id in run_ids:
        pair = pairs.get(run_id, {})
        pair.update(source_of(args.source, run_id))
        pairs[run_id] = pair
        if not pair.get("unverifiable"):
            for mode in MODES:
                if not finished(pair.get(mode)):
                    pair[mode] = run_mode(args, class_path, pair, mode, out / "coding-runs")
                    write_json(out / "pairs.json", [pairs[key] for key in run_ids if key in pairs])
            write_review(out, args.tasks_dir, pair)
        write_json(out / "pairs.json", [pairs[key] for key in run_ids if key in pairs])
        # 결과는 일부러 내지 않는다. 원인 분석을 먼저 평가해야 한다.
        print("%s: %s" % (pair["taskId"], "확인 불가 - " + pair_problem(pair) if pair_problem(pair) else "두 조건 실행 완료"))
    print("\n다음: %s 의 파일을 하나씩 보고 judge로 평가를 적은 뒤 summary를 실행하세요." % (out / "review"))
    return 0


def load_pairs(out):
    pairs = read_json(Path(out) / "pairs.json")
    if not pairs:
        sys.exit("%s 에 pairs.json이 없습니다. 먼저 run을 실행하세요." % out)
    return pairs


def command_judge(args):
    out = Path(args.out)
    pairs = [pair for pair in load_pairs(out) if pair["taskId"] == args.task]
    if not pairs:
        sys.exit("이 실험에 없는 과제입니다: " + args.task)
    if pair_problem(pairs[0]) or not analysis_of(pairs[0]):
        sys.exit("이 쌍은 평가할 원인 분석이 없습니다. 집계에서 \"확인 불가\"로 기록됩니다.")
    reason = read_text(args.reason_file) if args.reason_file else args.reason
    if not reason or not reason.strip():
        sys.exit("--reason 또는 --reason-file(UTF-8)로 근거 한 줄을 적어야 합니다.")
    verdict = VERDICT_NAMES[args.verdict]
    reviews = read_json(out / "analysis-review.json", {})
    if args.task in reviews:
        sys.exit("이미 평가를 적은 과제입니다. 수정 결과를 본 뒤 바꾸는 것을 막기 위해 다시 적을 수 없습니다.")
    reviews[args.task] = {"verdict": verdict, "reason": " ".join(reason.lstrip("\ufeff").split()),
                          "recordedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                          "recordedBeforeSummary": not (out / "summary.md").exists()}
    write_json(out / "analysis-review.json", reviews)
    print("기록했습니다: %s = %s" % (args.task, verdict))
    return 0


def passed(record):
    return record.get("status") in ("PASS_FIRST_TRY", "PASS_AFTER_FIX")


def fix_cell(record):
    """수정 결과 한 칸. 테스트가 돌지 않았으면 그 상태를 그대로 적는다."""
    outcome = record.get("outcome") or record.get("status")
    if outcome in ("PASSED", "TESTS_FAILED"):
        text = "%s (공개 실패 %s · 비공개 실패 %s)" % ("통과" if passed(record) else "실패", record.get("publicFailed"),
                                                 record.get("holdoutFailed"))
    else:
        text = "%s (테스트 실행 안 됨)" % outcome
    return text + (" · 1차와 같은 본문" if record.get("sameBodyAsFirst") else "")


def fix_body(record):
    return read_text(Path(record.get("runDirectory", "")) / "attempt-2" / "body.txt") if record.get("runDirectory") else None


def prompts_differ_only_by_analysis(pair):
    """두 조건의 수정 요청이 원인 분석을 덧붙인 부분만 다른지."""
    guided = read_text(Path(pair["guided"]["runDirectory"]) / "attempt-2" / "prompt.txt")
    diagnose = read_text(Path(pair["diagnose"]["runDirectory"]) / "attempt-2" / "prompt.txt")
    if guided is None or diagnose is None:
        return False
    analysis = analysis_of(pair)
    return guided == (diagnose.replace(ANALYSIS_MARK + analysis, "", 1) if analysis else diagnose)


def first_cell(pair):
    return "%s (공개 실패 %s · 비공개 실패 %s)" % (pair.get("firstOutcome") or "기록 없음",
                                           pair.get("firstPublicFailed"), pair.get("firstHoldoutFailed"))


def command_summary(args):
    out = Path(args.out)
    pairs = load_pairs(out)
    reviews = read_json(out / "analysis-review.json", {})
    waiting = [pair["taskId"] for pair in pairs
               if not pair_problem(pair) and analysis_of(pair) and pair["taskId"] not in reviews]
    if waiting:
        sys.exit("원인 분석 평가가 아직 없는 과제가 있습니다: %s\n%s 의 파일만 보고 judge로 먼저 적으세요."
                 % (", ".join(waiting), out / "review"))
    conditions = read_json(out / "conditions.json", {})
    valid = [pair for pair in pairs if not pair_problem(pair)]
    lines = ["# 같은 실패 답안에서 guided와 diagnose 비교", "",
             "1차 답안은 새로 받지 않았습니다. 원본 실행의 실패 본문과 공개 피드백을 두 조건에 똑같이 넣고, 조건마다 한 번만 고치게 한 뒤 "
             "공개·비공개 사례 전체로 판정했습니다. 원인 분석 평가는 수정 결과를 보기 전에 적은 것입니다.",
             "결론의 범위는 선정한 실패 답안 %d개, 수정 %d회입니다." % (len(pairs), 2 * len(valid)), "",
             "- 시험한 커밋: %s%s" % (conditions.get("commit"), " (커밋되지 않은 변경 있음)" if conditions.get("uncommittedChanges") else ""),
             "- 모델: %s" % ", ".join("%s (%s)" % item for item in (conditions.get("models") or {}).items()),
             "- 시드 %s · 온도 0 · 근거 off · 판정 환경 %s · 원본 %s" % (conditions.get("seed"), conditions.get("runtime"),
                                                           conditions.get("source")),
             "- 모델 요청마다 모델을 새로 올림: %s" % ("예" if conditions.get("freshModel") else "아니오"), ""]
    if conditions.get("runtime") != "docker":
        lines += ["**주의: 격리되지 않은 판정 환경(local)에서 돌린 결과입니다. 근거 자료로 쓰면 안 됩니다.**", ""]
    lines += ["## 판단표", "",
              "| 과제 | 1차 실패 현상 | guided 수정 결과 | diagnose 원인 판정·근거 | diagnose 수정 결과 | 두 조건의 차이 |",
              "|---|---|---|---|---|---|"]
    effect = {"둘 다 통과": [], "guided만 통과": [], "diagnose만 통과": [], "둘 다 실패": [], UNKNOWN: []}
    relation = {verdict: {"통과": [], "실패": []} for verdict in VERDICTS + (UNKNOWN,)}
    for pair in pairs:
        task, problem = pair["taskId"], pair_problem(pair)
        if problem:
            effect[UNKNOWN].append(task)
            lines.append("| %s | %s | %s | %s | %s | %s |" % (task, UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN, problem))
            continue
        guided, diagnose = pair["guided"], pair["diagnose"]
        review = reviews.get(task) if analysis_of(pair) else None
        verdict = review["verdict"] if review else UNKNOWN
        relation[verdict]["통과" if passed(diagnose) else "실패"].append(task)
        name = ("둘 다 통과" if passed(guided) and passed(diagnose) else "guided만 통과" if passed(guided)
                else "diagnose만 통과" if passed(diagnose) else "둘 다 실패")
        effect[name].append(task)
        same = (fix_body(guided) or "").split() == (fix_body(diagnose) or "").split() and fix_body(guided) is not None
        notes = [name, "수정 본문 같음" if same else "수정 본문 다름"]
        if not prompts_differ_only_by_analysis(pair):
            notes.append("주의: 두 수정 요청이 원인 분석 외에도 다름")
        lines.append("| %s | %s | %s | %s | %s | %s |" % (
            task, first_cell(pair), fix_cell(guided),
            "%s - %s" % (verdict, review["reason"].replace("|", "/")) if review else UNKNOWN + " - 분석을 받지 못함",
            fix_cell(diagnose), " · ".join(notes)))
    listed = lambda tasks: "%d건%s" % (len(tasks), " (" + ", ".join(tasks) + ")" if tasks else "")
    lines += ["", "## 수정 효과", ""]
    lines += ["- %s: %s" % (name, listed(tasks)) for name, tasks in effect.items() if name != UNKNOWN or tasks]
    lines += ["", "## 분석과 수정의 관계 (diagnose)", "", "| 원인 판정 | 수정 통과 | 수정 실패 |", "|---|---|---|"]
    lines += ["| %s | %s | %s |" % (verdict, listed(cells["통과"]), listed(cells["실패"])) for verdict, cells in relation.items()]
    lines += ["", "- 원인을 맞히고도 실패: " + listed(relation["정확"]["실패"]),
              "- 원인을 틀리고도 통과: " + listed(relation["틀림"]["통과"]), "", "## 상세 기록", ""]
    for pair in pairs:
        lines += ["### " + pair["taskId"], "", "- 원본 runId: " + pair["sourceRunId"],
                  "- 실패 본문 SHA-256: %s" % pair.get("bodySha256", UNKNOWN),
                  "- 공개 피드백 SHA-256: %s" % pair.get("feedbackSha256", UNKNOWN)]
        if pair_problem(pair):
            lines += ["- 확인 불가: " + pair_problem(pair), ""]
            continue
        review = reviews.get(pair["taskId"])
        lines += ["- 두 수정 요청이 원인 분석을 덧붙인 부분만 다름: " + ("예" if prompts_differ_only_by_analysis(pair) else "아니오")]
        if review:
            lines += ["- 원인 판정: %s - %s (기록 %s%s)" % (review["verdict"], review["reason"], review["recordedAt"],
                                                       "" if review.get("recordedBeforeSummary") else ", 집계가 만들어진 뒤에 적음")]
        for mode in MODES:
            record = pair[mode]
            lines += ["", "**%s** · runId %s" % (mode, record.get("runId")),
                      "- 모델 요청 %s회 (%s) · 보낸 시드 %s" % (record.get("requests"), ", ".join(map(str, record.get("requestPurposes") or [])),
                                                       ", ".join(map(str, record.get("sentSeeds") or []))),
                      "- 해시가 원본과 같음: 예",
                      "- 판정: %s · 최종 상태 %s" % (fix_cell(record), record.get("status"))]
            if mode == "diagnose":
                lines += ["- 원인 분석 원문:", "", "```", analysis_of(pair) or "(분석을 받지 못함)", "```"]
            lines += ["- 수정 본문:", "", "```", (fix_body(record) or "(본문 없음: %s)" % record.get("outcome")).rstrip("\n"), "```"]
        lines.append("")
    text = "\n".join(lines) + "\n"
    (out / "summary.md").write_text(text, encoding="utf-8")
    write_json(out / "summary.json", {"conditions": conditions, "effect": effect, "relation": relation,
                                      "reviews": reviews, "pairs": pairs})
    print(text)
    return 0


def main():
    parser = argparse.ArgumentParser(description="같은 실패 답안에서 guided와 diagnose 비교")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="두 조건을 실행하고 평가용 파일을 만든다")
    run.add_argument("--source", required=True, help="실패 답안을 가져올 이전 실험 폴더 (예: experiments/fifth)")
    run.add_argument("--out", required=True, help="새 결과 폴더 (예: experiments/sixth)")
    run.add_argument("--runs", default="", help="쉼표로 구분한 원본 runId. 비우면 5차 diagnose에서 분석이 만들어진 5건")
    run.add_argument("--model", required=True)
    run.add_argument("--seed", type=int, default=101)
    run.add_argument("--runtime", choices=("docker", "local"), default="docker")
    run.add_argument("--fresh-model", action="store_true",
                     help="모델 요청마다 모델을 내렸다가 다시 올린다. 직전 요청에 따라 응답이 달라지는 영향을 없앤다")
    run.add_argument("--ollama-url", default=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"))
    run.add_argument("--tasks-dir", default=str(ROOT / "coding-tasks"))
    run.add_argument("--classpath", default="", help="비우면 gradle에서 얻는다")
    run.add_argument("--run-timeout", type=int, default=1800)
    judge = commands.add_parser("judge", help="원인 분석 평가를 적는다 (수정 결과를 보기 전에)")
    judge.add_argument("--out", required=True)
    judge.add_argument("--task", required=True)
    judge.add_argument("--verdict", required=True, choices=sorted(VERDICT_NAMES),
                       help="correct(정확), partial(부분 정확), wrong(틀림)")
    judge.add_argument("--reason", default="", help="근거 한 줄")
    judge.add_argument("--reason-file", default="", help="근거 한 줄을 적은 UTF-8 파일. 명령줄의 한글이 깨지는 환경에서 쓴다")
    summary = commands.add_parser("summary", help="판단표를 만든다 (평가가 모두 적힌 뒤)")
    summary.add_argument("--out", required=True)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.command == "run" and Path(args.out).resolve() == Path(args.source).resolve():
        sys.exit("--out은 원본 폴더와 달라야 합니다. 이전 실험 폴더는 그대로 둡니다.")
    return {"run": command_run, "judge": command_judge, "summary": command_summary}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
