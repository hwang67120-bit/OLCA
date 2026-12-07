#!/usr/bin/env python3
"""이전 실험 기록에서 '틀린 값을 낸 답안 → 고쳐서 통과한 답안' 사례를 뽑는다(11차, 학습 조건 A·B가 함께 쓰는 자료).

사례 하나는 실제 실행 한 번 안의 연속한 두 시도다.
- 고치기 전: 실행은 됐고 공개 사례에서 기대값과 다른 값을 냈다(판정 기록 judge-result.json에 입력·기대값·실제값이 있다).
- 고친 뒤: 바로 다음 시도이고 공개·비공개 사례 전체를 통과했다.
아무것도 새로 쓰지 않는다. 본문 둘과 반례는 기록에서 그대로 가져오고, 어느 실행의 몇 번째 시도인지 함께 적는다.

쓰지 않는 것(이유별로 세어 summary.md에 적는다):
- 형식 오류·컴파일 오류·허용되지 않은 연산·예외·시간 초과만 고친 수정
- 틀린 값이 비공개 사례에서만 난 수정(보여 줄 공개 반례가 없다)
- guided·diagnose 흐름의 수정(나빠진 수정을 버리므로 직전 시도가 고친 기준이라고 확정할 수 없다)
- 주입 답안이 섞인 실행, 하드코딩이 의심된 통과

묶음은 10차와 같은 방식(문제 단위, 같은 시드)이라 같은 과제 목록이면 10차와 같은 묶음이 나온다.

자료가 모자라면(--min-* 기준) summary.md까지 쓰고 종료 코드 3으로 끝난다. 그때는 학습하지 않고 건수를 먼저 보고한다.

사용:
  python scripts/finetune/build-repair-dataset.py --sources experiments/first … --out experiments/eleventh/data
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PASS_STATUSES = ("PASS_FIRST_TRY", "PASS_AFTER_FIX")
MAX_COUNTEREXAMPLES = 3


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = load("build-dataset")
problem_of, language_of = base.problem_of, base.language_of


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def wrong_value_cases(judge_result):
    """공개 사례 가운데 실행은 됐고 값이 틀린 것. 예외, 입력 변경은 넣지 않는다."""
    found = []
    for case in (judge_result or {}).get("cases") or []:
        if (case.get("visibility") == "public" and not case.get("passed") and case.get("error") is None
                and case.get("actual") is not None and not case.get("inputMutated")):
            found.append(dict(name=case.get("name"), input=case.get("input"), expected=case.get("expected"),
                              actual=case.get("actual")))
    return found


def collect(sources):
    prompts = defaultdict(list)          # taskId → [(startedAt, system, user)]
    found = []                           # 사례 후보
    other = Counter()                    # 쓰지 않은 수정, 이유별
    for source in sources:
        runs_dir = Path(source) / "coding-runs"
        if not runs_dir.is_dir():
            sys.exit("실행 기록 폴더가 없습니다: %s" % runs_dir)
        for run_dir in sorted(path for path in runs_dir.iterdir() if path.is_dir()):
            result = base.read_json(run_dir / "result.json")
            if not result or not result.get("taskId"):
                continue
            task_id = result["taskId"]
            if result.get("evidenceCount", 0) == 0 and not (run_dir / "fixed-start.json").exists():
                parts = base.split_prompt(base.read_text(run_dir / "attempt-1" / "prompt.txt") or "")
                if parts:
                    prompts[task_id].append((result.get("startedAt") or "", parts[0], parts[1]))
            if result.get("status") != "PASS_AFTER_FIX":
                continue
            attempts = {attempt.get("attempt"): attempt for attempt in result.get("attempts") or []}
            passing = [number for number, attempt in attempts.items() if attempt.get("outcome") == "PASSED"]
            if not passing:
                continue
            fixed_number = max(passing)
            fixed, before = attempts[fixed_number], attempts.get(fixed_number - 1)
            if result.get("containsInjectedAnswer"):
                other["주입 답안이 섞인 실행"] += 1
                continue
            if fixed.get("hardcodingSuspected"):
                other["하드코딩이 의심된 통과"] += 1
                continue
            if before is None:
                other["직전 시도 기록 없음"] += 1
                continue
            if result.get("selfCheckMode") in ("guided", "diagnose"):
                other["guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음)"] += 1
                continue
            outcome = before.get("outcome")
            if outcome != "TESTS_FAILED":
                other["직전 시도가 틀린 값이 아님: %s" % outcome] += 1
                continue
            judge_file = run_dir / ("attempt-%d" % (fixed_number - 1)) / "judge" / "judge-result.json"
            judge_result = base.read_json(judge_file)
            if judge_result is None:
                other["직전 시도의 판정 기록 없음"] += 1
                continue
            counterexamples = wrong_value_cases(judge_result)
            if not counterexamples:
                other["공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패)"] += 1
                continue
            wrong = base.read_text(run_dir / ("attempt-%d" % (fixed_number - 1)) / "body.txt")
            right = base.read_text(run_dir / ("attempt-%d" % fixed_number) / "body.txt")
            if not wrong or not wrong.strip() or not right or not right.strip():
                other["본문 파일 없음"] += 1
                continue
            requests = (base.read_json(run_dir / "model-requests.json") or {}).get("requests") or []
            found.append(dict(
                taskId=task_id, wrongBody=wrong.rstrip("\n"), passBody=right.rstrip("\n"),
                counterexamples=counterexamples[:MAX_COUNTEREXAMPLES], publicWrongValueCases=len(counterexamples),
                source=Path(source).as_posix(), runId=result.get("runId", run_dir.name), wrongAttempt=fixed_number - 1,
                passAttempt=fixed_number, judgeResultFile=judge_file.as_posix(),      # 운영체제와 무관하게 / 로 적는다
                flow=result.get("selfCheckMode") or "base", sourceModel=requests[0].get("model") if requests else None))
    return prompts, found, other


def build(sources, folds, split_seed, max_per_task, all_tasks=None):
    prompts, found, other = collect(sources)
    task_ids = set(all_tasks or []) | set(prompts) | {row["taskId"] for row in found}
    fold_of = base.assign_folds({problem_of(task) for task in task_ids}, folds, split_seed)

    by_task = defaultdict(list)
    for row in found:
        by_task[row["taskId"]].append(row)
    cases = []
    for task_id in sorted(by_task):
        if not prompts.get(task_id):
            other["근거 없는 1차 프롬프트를 찾지 못한 과제"] += len(by_task[task_id])
            continue
        _, system, user = max(prompts[task_id])
        pair = lambda row: (row["wrongBody"], row["passBody"])
        counts = Counter(pair(row) for row in by_task[task_id])
        first = {}
        for row in by_task[task_id]:
            first.setdefault(pair(row), row)
        # 여러 실행에서 되풀이된 수정부터, 같으면 해시순(실행 순서에 좌우되지 않게).
        chosen = sorted(counts, key=lambda key: (-counts[key], sha(key[0] + "\0" + key[1])))
        other["과제당 상한을 넘어 뺀 서로 다른 수정"] += max(0, len(chosen) - max_per_task)
        for key in chosen[:max_per_task]:
            row = dict(first[key])
            row.update(caseId=sha(task_id + "\0" + key[0] + "\0" + key[1])[:12], problem=problem_of(task_id),
                       language=language_of(task_id), fold=fold_of[problem_of(task_id)], system=system, user=user,
                       wrongBodySha256=sha(key[0]), passBodySha256=sha(key[1]), seenInRuns=counts[key])
            cases.append(row)
    other = {reason: count for reason, count in other.items() if count}
    return dict(cases=cases, foldOf=fold_of, taskIds=sorted(task_ids), other=other, candidates=len(found))


def shortage(built, folds, min_cases, min_problems, min_train_cases):
    """기준에 못 미치는 항목들. 비어 있으면 진행한다."""
    cases = built["cases"]
    lacking = []
    if len(cases) < min_cases:
        lacking.append("사례 %d개 (기준 %d개 이상)" % (len(cases), min_cases))
    problems = {case["problem"] for case in cases}
    if len(problems) < min_problems:
        lacking.append("사례가 있는 문제 %d개 (기준 %d개 이상)" % (len(problems), min_problems))
    for fold in range(folds):
        train = sum(1 for case in cases if case["fold"] != fold)
        if train < min_train_cases:
            lacking.append("묶음 %d을 평가할 때 학습에 쓸 사례 %d개 (기준 %d개 이상)" % (fold, train, min_train_cases))
    return lacking


def markdown(built, folds, split_seed, max_per_task, sources, lacking):
    cases, fold_of = built["cases"], built["foldOf"]
    per_task = Counter(case["taskId"] for case in cases)
    lines = ["# 11차 학습 자료: 틀린 값을 낸 답안을 고쳐 통과한 사례", "",
             "- 출처: " + ", ".join(str(source) for source in sources),
             "- 조건에 맞는 수정 %d건에서 서로 다른 (고치기 전, 고친 뒤) 쌍을 과제당 최대 %d개까지 골라 사례 %d개."
             % (built["candidates"], max_per_task, len(cases)),
             "- 사례가 있는 문제 %d개, 과제 %d개. 묶음 %d개(문제 단위), 나눔 시드 %d."
             % (len({case["problem"] for case in cases}), len(per_task), folds, split_seed),
             "- 흐름별: " + (", ".join("%s %d" % item for item in sorted(Counter(case["flow"] for case in cases).items())) or "-"),
             "- 원래 답안을 낸 모델별: " + (", ".join("%s %d" % item for item in sorted(
                 Counter(str(case["sourceModel"]) for case in cases).items())) or "-"), ""]
    lines += ["## 진행 여부", ""]
    lines += (["**자료 부족. 학습하지 않고 이 표를 먼저 보고합니다.**", ""] + ["- " + item for item in lacking]
              if lacking else ["기준을 채웠습니다."]) + [""]
    lines += ["## 쓰지 않은 수정 (별도 집계)", ""]
    lines += ["- %s: %d" % item for item in sorted(built["other"].items())] or ["- 없음"]
    lines += ["", "## 묶음별", "", "| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 사례 | 그 사례의 문제 수 | 평가 과제 수 |", "|---|---|---|---|"]
    for fold in range(folds):
        train = [case for case in cases if case["fold"] != fold]
        lines.append("| %d | %d | %d | %d |" % (fold, len(train), len({case["problem"] for case in train}),
                                                sum(1 for task in built["taskIds"] if fold_of[problem_of(task)] == fold)))
    lines += ["", "## 문제별", "", "| 묶음 | 문제 | 과제별 사례 수 |", "|---|---|---|"]
    for problem in sorted(fold_of, key=lambda name: (fold_of[name], name)):
        tasks = [task for task in built["taskIds"] if problem_of(task) == problem]
        lines.append("| %d | %s | %s |" % (fold_of[problem], problem,
                                           ", ".join("%s %d" % (language_of(task), per_task[task]) for task in tasks)))
    lines += ["", "## 사례 출처", "", "| 사례 | 과제 | 실행 | 고치기 전 → 고친 뒤 시도 | 흐름 | 같은 수정이 나온 실행 수 | 공개 반례 수 |",
              "|---|---|---|---|---|---|---|"]
    for case in cases:
        lines.append("| %s | %s | %s / %s | %d → %d | %s | %d | %d |" % (
            case["caseId"], case["taskId"], case["source"], case["runId"], case["wrongAttempt"], case["passAttempt"],
            case["flow"], case["seenInRuns"], case["publicWrongValueCases"]))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="틀린 값 → 통과 수정 사례 뽑기")
    parser.add_argument("--sources", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--tasks-dir", default=str(HERE.parents[1] / "coding-tasks"))
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--split-seed", type=int, default=1)
    parser.add_argument("--max-per-task", type=int, default=3)
    parser.add_argument("--min-cases", type=int, default=40, help="전체 사례 수 기준 (기본 40)")
    parser.add_argument("--min-problems", type=int, default=10, help="사례가 있는 문제 수 기준 (기본 10)")
    parser.add_argument("--min-train-cases", type=int, default=25, help="묶음마다 학습에 쓸 사례 수 기준 (기본 25)")
    args = parser.parse_args()
    out = Path(args.out)
    if any(out.resolve() == Path(source).resolve() for source in args.sources):
        sys.exit("결과 폴더가 출처 폴더와 같습니다.")
    tasks_dir = Path(args.tasks_dir)
    all_tasks = sorted(path.name for path in tasks_dir.iterdir() if (path / "task.properties").is_file()) if tasks_dir.is_dir() else []

    built = build(args.sources, args.folds, args.split_seed, args.max_per_task, all_tasks)
    lacking = shortage(built, args.folds, args.min_cases, args.min_problems, args.min_train_cases)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "cases.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for case in built["cases"]:
            stream.write(json.dumps(case, ensure_ascii=False) + "\n")
    (out / "folds.json").write_text(json.dumps(dict(folds=args.folds, splitSeed=args.split_seed, problems=built["foldOf"]),
                                               ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for fold in range(args.folds):
        tasks = [task for task in built["taskIds"] if built["foldOf"][problem_of(task)] == fold]
        (out / ("fold-%d-tasks.txt" % fold)).write_text(",".join(tasks) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(markdown(built, args.folds, args.split_seed, args.max_per_task, args.sources, lacking),
                                    encoding="utf-8")
    print(json.dumps(dict(cases=len(built["cases"]), enough=not lacking, lacking=lacking, out=str(out)), ensure_ascii=False))
    if lacking:
        sys.exit(3)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
