#!/usr/bin/env python3
"""11차 자료 수집의 배치별 집계. 기존 기록(1~9차)과 새 수집 폴더를 합쳐 build-repair-dataset.py와 같은 기준으로 다시 세고,
과제마다 사례가 어느 단계에서 생기거나 사라지는지 보여 준다. 추출·중복 제거·상한·묶음 기준은 build-repair-dataset.py의 것을 그대로 부른다.

과제별 단계(새 수집 실행만 센다):
  실행 수 → 1차에 통과한 실행(자료가 안 생김) → 공개 사례에서 틀린 값을 낸 시도가 있는 실행
  → 그 바로 다음 시도가 전체 통과한 실행 → 서로 다른 (오답, 통과) 쌍 → 상한 적용 후 순증 사례

판정:
  기준 충족            세 기준을 모두 채웠다. 수집을 멈춘다.
  두 배치 연속 0개     마지막 두 배치에서 새로 채택된 사례가 없다. 수집을 멈춘다.
  계속                 next-tasks.txt의 과제로 다음 배치를 돌린다. 수집에서 한 번도 돌리지 않은 과제가 남아 있으면
                       그 과제 전부가 다음 배치이고, 없으면 고친 기록이 있는 과제가 먼저다.

사용:
  python scripts/finetune/collect-report.py --base-sources experiments/first … experiments/ninth \
      --batches experiments/eleventh-collect/batch-1 --out experiments/eleventh-collect/report-1
결과(<out>): report.md, report.json, next-tasks.txt(다음 배치의 --tasks 값. 멈출 때는 빈 파일)
"""
import argparse
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


repair = load("build-repair-dataset")
base = repair.base
problem_of = repair.problem_of


def funnel(sources):
    """과제별 단계 수. 실행 하나는 단계마다 한 번만 센다."""
    stages = defaultdict(Counter)
    for source in sources:
        runs_dir = Path(source) / "coding-runs"
        if not runs_dir.is_dir():
            sys.exit("실행 기록 폴더가 없습니다: %s" % runs_dir)
        for run_dir in sorted(path for path in runs_dir.iterdir() if path.is_dir()):
            result = base.read_json(run_dir / "result.json")
            if not result or not result.get("taskId"):
                continue
            row = stages[result["taskId"]]
            row["runs"] += 1
            status = result.get("status")
            if status in ("ENV_UNVERIFIABLE",):
                row["unverifiable"] += 1
                continue
            if status == "PASS_FIRST_TRY":
                row["firstTryPass"] += 1
                continue
            outcomes = {attempt.get("attempt"): attempt.get("outcome") for attempt in result.get("attempts") or []}
            wrong_attempts = []
            for number, outcome in sorted(outcomes.items()):
                if outcome != "TESTS_FAILED":
                    continue
                judged = base.read_json(run_dir / ("attempt-%d" % number) / "judge" / "judge-result.json")
                if repair.wrong_value_cases(judged):
                    wrong_attempts.append(number)
            if not wrong_attempts:
                row["failedOtherwise"] += 1          # 형식·컴파일·연산 차단·예외·비공개 사례로만 실패
                continue
            row["publicWrong"] += 1
            if any(outcomes.get(number + 1) == "PASSED" for number in wrong_attempts):
                row["fixedNext"] += 1
            elif status == "PASS_AFTER_FIX":
                row["fixedLater"] += 1               # 통과는 했지만 틀린 값 바로 다음 시도는 아니었다
            else:
                row["neverFixed"] += 1
    return stages


def snapshot(sources, args, all_tasks):
    built = repair.build(sources, args.folds, args.split_seed, args.max_per_task, all_tasks)
    cases = built["cases"]
    return dict(built=built, ids={case["caseId"] for case in cases}, perTask=Counter(case["taskId"] for case in cases),
                perFold=Counter(case["fold"] for case in cases), problems=len({case["problem"] for case in cases}),
                train=[sum(1 for case in cases if case["fold"] != fold) for fold in range(args.folds)],
                lacking=repair.shortage(built, args.folds, args.min_cases, args.min_problems, args.min_train_cases))


def analyze(args, all_tasks):
    snapshots = [snapshot(args.base_sources, args, all_tasks)]
    for index in range(len(args.batches)):
        snapshots.append(snapshot(list(args.base_sources) + list(args.batches[:index + 1]), args, all_tasks))
    # 과제당 상한 안에서 여러 번 나온 수정이 앞서므로, 새 기록이 들어오면 이미 채택된 사례가 밀려날 수 있다. 추가·유지·탈락을 모두 센다.
    changes = [dict(added=sorted(after["ids"] - before["ids"]), kept=sorted(after["ids"] & before["ids"]),
                    dropped=sorted(before["ids"] - after["ids"])) for before, after in zip(snapshots, snapshots[1:])]
    added = [len(change["added"]) for change in changes]
    last = snapshots[-1]
    if not last["lacking"]:
        verdict = "기준 충족"
    elif len(added) >= 2 and added[-1] == 0 and added[-2] == 0:
        verdict = "두 배치 연속 0개"
    else:
        verdict = "계속"

    new_stages, all_stages = funnel(args.batches), funnel(list(args.base_sources) + list(args.batches))
    pairs = defaultdict(set)
    for row in repair.collect(args.batches)[1]:
        pairs[row["taskId"]].add((row["wrongBody"], row["passBody"]))
    fold_of = last["built"]["foldOf"]
    open_tasks = [task for task in all_tasks if last["perTask"][task] < args.max_per_task]
    # 기준에 못 미친 묶음을 가장 많이 돕는 과제부터. 묶음 f의 사례는 f를 뺀 나머지 묶음의 학습 자료만 늘린다.
    short = [fold for fold in range(args.folds) if last["train"][fold] < args.min_train_cases]
    helps = lambda task: sum(1 for fold in short if fold != fold_of[problem_of(task)])
    order = lambda task: (-helps(task), last["perFold"][fold_of[problem_of(task)]], task)
    first = sorted((task for task in open_tasks if all_stages[task]["fixedNext"] > 0), key=order)
    second = sorted((task for task in open_tasks if task not in first and new_stages[task]["publicWrong"] > 0), key=order)
    # 수집에서 한 번도 돌리지 않은 과제가 남아 있으면 그것부터 전부 돌려 본다(사례가 나오는 과제인지 아직 모른다).
    unexplored = sorted((task for task in open_tasks if new_stages[task]["runs"] == 0), key=order)
    if verdict != "계속":
        next_tasks = []
    elif unexplored:
        next_tasks = unexplored
    else:
        next_tasks = (first + second)[:args.max_next_tasks]
    return dict(snapshots=snapshots, added=added, changes=changes, verdict=verdict, newStages=new_stages, pairs=pairs, foldOf=fold_of,
                first=first, second=second, unexplored=unexplored, nextTasks=next_tasks)


def markdown(args, result, all_tasks):
    snapshots, last, start = result["snapshots"], result["snapshots"][-1], result["snapshots"][0]
    folds = range(args.folds)
    lines = ["# 11차 자료 수집 집계 (배치 %d까지)" % len(args.batches), "",
             "**판정: %s**" % {"기준 충족": "기준 충족 — 수집을 멈춥니다.",
                              "두 배치 연속 0개": "두 배치 연속 새 사례 0개 — 수집을 멈춥니다. 아래 과제별 단계에서 사례가 사라진 곳을 확인합니다.",
                              "계속": "계속 — 다음 배치를 돌립니다."}[result["verdict"]], ""]
    if last["lacking"]:
        lines += ["아직 못 채운 기준:", ""] + ["- " + item for item in last["lacking"]] + [""]
    lines += ["## 배치별 누적", "",
              "| 시점 | 새 실행 | 새로 채택된 사례 | 유지된 사례 | 탈락한 사례 | 전체 사례 | 사례가 있는 문제 | " +
              " | ".join("묶음 %d 학습 가능" % fold for fold in folds) + " |", "|---|---|---|---|---|---|---|" + "---|" * args.folds]
    for index, shot in enumerate(snapshots):
        runs = "-" if index == 0 else str(sum(row["runs"] for row in funnel([args.batches[index - 1]]).values()))
        change = result["changes"][index - 1] if index else None
        lines.append("| %s | %s | %s | %s | %s | %d | %d | %s |" % (
            "기존 기록" if index == 0 else "배치 %d" % index, runs, *(("-", "-", "-") if not change else (
                str(len(change["added"])), str(len(change["kept"])), str(len(change["dropped"])))),
            len(shot["ids"]), shot["problems"], " | ".join(str(count) for count in shot["train"])))
    dropped = [(index + 1, case) for index, change in enumerate(result["changes"]) for case in change["dropped"]]
    lines += ["", "전체 사례 = 직전 시점의 사례 − 탈락 + 새로 채택. 탈락은 새 기록이 들어와 과제당 상한 안의 순위에서 밀려난 사례입니다."]
    lines += ["- 배치 %d에서 탈락: %s" % item for item in dropped]
    lines += ["", "기준: 사례 %d개 이상, 문제 %d개 이상, 묶음마다 학습 가능 %d개 이상. 과제당 최대 %d개."
              % (args.min_cases, args.min_problems, args.min_train_cases, args.max_per_task), "",
              "묶음별 사례 수(누적): " + ", ".join("묶음 %d — %d" % (fold, last["perFold"][fold]) for fold in folds), "",
              "## 과제별 단계 (새 수집 실행)", "",
              "| 과제 | 묶음 | 실행 | 1차 통과 | 공개 오답을 낸 실행 | 바로 다음 시도에 전체 통과 | 끝내 못 고침 | 다른 이유로만 실패 | 서로 다른 쌍 | 기존 사례 | 누적 사례 | 순증 | 남은 자리 |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for task in sorted(result["newStages"], key=lambda name: (result["foldOf"][problem_of(name)], name)):
        row = result["newStages"][task]
        lines.append("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %+d | %d |" % (
            task, result["foldOf"][problem_of(task)], row["runs"], row["firstTryPass"], row["publicWrong"], row["fixedNext"],
            row["neverFixed"] + row["fixedLater"], row["failedOtherwise"] + row["unverifiable"], len(result["pairs"][task]),
            start["perTask"][task], last["perTask"][task], last["perTask"][task] - start["perTask"][task],
            args.max_per_task - last["perTask"][task]))
    lines += ["", "읽는 법: '1차 통과'가 실행 수와 같으면 처음부터 다 맞혀 자료가 생기지 않는 과제입니다. "
              "'공개 오답'은 있는데 '바로 다음 시도에 전체 통과'가 0이면 틀리기는 하지만 고치지 못하는 과제입니다. "
              "'서로 다른 쌍'보다 순증이 적으면 기존 사례와 겹쳤거나 과제당 상한에 걸린 것입니다. "
              "'바로 다음 시도에 전체 통과'에는 guided·diagnose 흐름처럼 추출 기준에서 빠지는 실행도 들어 있습니다.", "",
              "## 쓰지 않은 수정 (누적, 이유별)", ""]
    lines += ["- %s: %d" % item for item in sorted(last["built"]["other"].items())] or ["- 없음"]
    lines += ["", "## 다음 배치", ""]
    if result["verdict"] != "계속":
        lines.append("없음(수집 종료).")
    else:
        lines += ["- 먼저: 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제 — " + (", ".join(result["first"]) or "없음"),
                  "- 다음: 이번 수집에서 공개 오답은 냈지만 아직 고친 기록이 없고 자리가 남은 과제 — " + (", ".join(result["second"]) or "없음"),
                  "- 아직 한 번도 돌리지 않은 과제 — " + (", ".join(result["unexplored"]) or "없음"),
                  "- 돌리지 않은 과제가 남아 있으면 그 과제 전부가 다음 배치입니다. 없으면 '먼저'와 '다음'에서 "
                  "기준에 못 미친 묶음을 많이 돕는 과제를 앞에 두고 최대 %d개까지 고릅니다." % args.max_next_tasks, "",
                  "`--tasks " + (",".join(result["nextTasks"]) or "(대상 없음)") + "`"]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="11차 자료 수집 배치별 집계")
    parser.add_argument("--base-sources", nargs="+", required=True, help="기존 기록(1~9차 실험 폴더)")
    parser.add_argument("--batches", nargs="+", required=True, help="새 수집 폴더들, 돌린 순서대로")
    parser.add_argument("--out", required=True)
    parser.add_argument("--tasks-dir", default=str(HERE.parents[1] / "coding-tasks"))
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--split-seed", type=int, default=1)
    parser.add_argument("--max-per-task", type=int, default=3)
    parser.add_argument("--min-cases", type=int, default=40)
    parser.add_argument("--min-problems", type=int, default=10)
    parser.add_argument("--min-train-cases", type=int, default=25)
    parser.add_argument("--max-next-tasks", type=int, default=12, help="다음 배치에 넣을 과제 수 상한 (기본 12)")
    args = parser.parse_args()
    tasks_dir = Path(args.tasks_dir)
    all_tasks = sorted(path.name for path in tasks_dir.iterdir() if (path / "task.properties").is_file()) if tasks_dir.is_dir() else []
    result = analyze(args, all_tasks)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    text = markdown(args, result, all_tasks)
    (out / "report.md").write_text(text, encoding="utf-8")
    (out / "next-tasks.txt").write_text(",".join(result["nextTasks"]) + ("\n" if result["nextTasks"] else ""), encoding="utf-8")
    last = result["snapshots"][-1]
    (out / "report.json").write_text(json.dumps(dict(
        verdict=result["verdict"], addedPerBatch=result["added"], changesPerBatch=result["changes"], cases=len(last["ids"]), problems=last["problems"],
        trainPerFold=last["train"], lacking=last["lacking"], nextTasks=result["nextTasks"],
        stages={task: dict(row) for task, row in result["newStages"].items()}), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
