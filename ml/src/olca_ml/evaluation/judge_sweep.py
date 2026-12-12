#!/usr/bin/env python3
"""빌린 GPU에서 만든 조합별 1차 답안을 재생 서버로 판정하고, 조합을 나란히 놓는다.

먼저 다른 터미널에서 재생 서버를 띄운다(답안이 있는 gen 폴더 전부):
  python3 ml/run.py inference.serve_replay --responses experiments/sweep/*/gen --port 11600
그다음:
  python3 ml/run.py evaluation.judge_sweep --root experiments/sweep --folds experiments/lora-aa/data/folds.json \
      --out experiments/sweep-judge --classpath "$CP" --parallel 3

- 모델(조합·에폭·묶음) 하나마다 run-matrix.py를 평소 조건으로 돌린다. 과제는 그 묶음의 평가 과제 10개뿐이다.
- 재생 서버에는 1차 답안만 있으므로 1차 결과(firstOutcome)만 읽는다. 최종 상태는 표에 넣지 않는다.
- 끝난 모델은 건너뛴다. --report-only 는 판정 없이 표만 다시 만든다.
- 조합 하나의 합계는 묶음 다섯 개가 모두 있을 때만 50개 기준으로 적는다. 빠진 묶음이 있으면 따로 표시한다.
결과(<out>): runs/<모델>/runs.jsonl (커밋하지 않는다), sweep-judge.md, sweep-judge.json (답안 본문 없음)
"""
from olca_ml.paths import REPO_ROOT
import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = REPO_ROOT
SET = re.compile(r"r(\d+)-lr(.+)-pt(\d+)")
MODEL = re.compile(r"(.+?)(?:-e(\d+))?-fold(\d+)")
NOISE = 8   # A/A에서 학습 시드만 바꿨을 때 통과가 뒤집힌 과제 수(50개 중)


def models_of(root):
    """{모델: (조합, 에폭 또는 None, 묶음)}. 각 조합의 gen/generation.json에 등록된 모델만."""
    found = {}
    for path in sorted(Path(root).glob("*/gen/generation.json")):
        for name, meta in json.loads(path.read_text(encoding="utf-8")).get("models", {}).items():
            match = MODEL.fullmatch(name)
            if not match or int(match.group(3)) != meta.get("fold"):
                sys.exit("모델 이름과 묶음이 맞지 않습니다: %s (%s)" % (name, path))
            found[name] = (match.group(1), int(match.group(2)) if match.group(2) else None, int(match.group(3)))
    return found


def fold_tasks(folds_file, tasks_dir):
    problems = json.loads(Path(folds_file).read_text(encoding="utf-8"))["problems"]
    tasks = defaultdict(list)
    for path in sorted(Path(tasks_dir).iterdir()):
        language, _, problem = path.name.partition("-")
        if (path / "task.properties").is_file() and problem in problems:
            tasks[problems[problem]].append(path.name)
    return tasks


def read_runs(folder):
    path = Path(folder) / "runs.jsonl"
    if not path.is_file():
        return []
    with path.open(encoding="utf-8") as lines:
        return [json.loads(line) for line in lines if line.strip()]


def finished(folder, tasks):
    done = {run["taskId"] for run in read_runs(folder) if run.get("status") != "RUN_ERROR"}
    return set(tasks) <= done


def command(args, model, tasks, folder):
    line = [sys.executable, "-m", "olca_ml.evaluation.run_matrix", "--out", str(folder), "--models", model,
            "--tasks", ",".join(tasks), "--evidence", "off", "--seeds", "101", "--ollama-url", args.replay_url,
            "--tasks-dir", args.tasks_dir, "--policy-version", args.policy_version]
    return line + (["--classpath", args.classpath] if args.classpath else [])


def judge(args, models, tasks):
    out = Path(args.out) / "runs"
    todo = [(model, tasks[fold]) for model, (_, _, fold) in sorted(models.items())
            if not finished(out / model, tasks[fold])]
    print("판정할 모델 %d개 (끝난 %d개는 건너뜀)" % (len(todo), len(models) - len(todo)), file=sys.stderr)
    if args.dry_run:
        for model, chosen in todo:
            print(" ".join(command(args, model, chosen, out / model)))
        return []

    def one(item):
        model, chosen = item
        done = subprocess.run(command(args, model, chosen, out / model), cwd=ROOT, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE, env=os.environ.copy())
        ok = done.returncode == 0 and finished(out / model, chosen)
        print("%s %s" % ("완료" if ok else "실패", model), file=sys.stderr)
        return None if ok else dict(model=model, returncode=done.returncode,
                                    stderrTail=done.stderr.decode("utf-8", errors="replace")[-300:])

    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        return [failure for failure in pool.map(one, todo) if failure]


def build(args, models, tasks):
    per_model, task_pass = {}, defaultdict(dict)
    for model, (name, epoch, fold) in models.items():
        runs = [run for run in read_runs(Path(args.out) / "runs" / model) if run.get("status") != "RUN_ERROR"]
        seen = {run["taskId"]: run for run in runs}
        if set(tasks[fold]) <= set(seen):
            key = (name, epoch)
            per_model[model] = dict(set=name, epoch=epoch, fold=fold, tasks=len(tasks[fold]),
                                    firstPass=sum(seen[t].get("firstOutcome") == "PASSED" for t in tasks[fold]),
                                    firstOutcomes=dict(sorted(Counter(str(seen[t].get("firstOutcome")) for t in tasks[fold]).items())))
            for task in tasks[fold]:
                task_pass[key][task] = seen[task].get("firstOutcome") == "PASSED"
    combos = []
    base = task_pass.get(("base", None), {})
    for (name, epoch), passed in sorted(task_pass.items(), key=lambda item: (item[0][0] != "base", item[0][0], item[0][1] or 0)):
        rows = [m for m in per_model.values() if m["set"] == name and m["epoch"] == epoch]
        outcomes = Counter()
        for row in rows:
            outcomes.update(row["firstOutcomes"])
        shape = SET.fullmatch(name)
        shared = [task for task in passed if task in base]
        combos.append(dict(
            set=name, epoch=epoch, rank=int(shape.group(1)) if shape else None, learningRate=shape.group(2) if shape else None,
            perTask=int(shape.group(3)) if shape else None, folds=sorted(row["fold"] for row in rows), tasks=len(passed),
            complete=len(passed) == sum(len(group) for group in tasks.values()), firstPass=sum(passed.values()),
            firstPassPerFold={str(row["fold"]): row["firstPass"] for row in sorted(rows, key=lambda r: r["fold"])},
            firstOutcomes=dict(sorted(outcomes.items())),
            baseFirstPassOnSameTasks=sum(base[t] for t in shared) if shared else None,
            gainedOverBase=sorted(t for t in shared if passed[t] and not base[t]),
            lostFromBase=sorted(t for t in shared if base[t] and not passed[t])))
    full = {(c["rank"], c["learningRate"], c["perTask"], c["epoch"]): c for c in combos if c["complete"] and c["set"] != "base"}
    axes = dict(rank=0, learningRate=1, perTask=2, epoch=3)
    pairs = {}
    for axis, index in axes.items():      # 한 축만 다르고 나머지가 같은 조합끼리만 견준다
        groups = defaultdict(dict)
        for key, combo in full.items():
            groups[key[:index] + key[index + 1:]][key[index]] = combo["firstPass"]
        pairs[axis] = [dict(others=dict(zip([a for a in axes if a != axis], rest)),
                            firstPassByLevel={str(level): value for level, value in sorted(levels.items(), key=lambda i: str(i[0]))})
                       for rest, levels in sorted(groups.items(), key=str) if len(levels) > 1]
    always = sorted(t for t in base if not any(passed.get(t) for passed in task_pass.values()))
    return dict(noiseReference=NOISE, models=len(models), judgedModels=len(per_model), combos=combos, pairsByAxis=pairs,
                tasksNeverFirstPassedAnywhere=always, perModel=per_model)


def text(report):
    out = ["# 학습 조합별 1차 결과 (재생 판정)", "",
           "재생 서버에는 1차 답안만 있어 1차 결과만 적습니다. 등록 모델 %d개 중 %d개를 판정했습니다." % (
               report["models"], report["judgedModels"]), "",
           "## 조합별", "",
           "| 조합 | 에폭 | 묶음 | 과제 | 1차 통과 | 같은 과제의 기반 | 차이 | 기반보다 얻음 | 기반에서 잃음 | 묶음별 1차 통과 | 1차 결과별 수 |",
           "|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for c in report["combos"]:
        base = c["baseFirstPassOnSameTasks"]
        out.append("| %s | %s | %s%s | %d | %d | %s | %s | %d | %d | %s | %s |" % (
            c["set"], c["epoch"] or "-", ",".join(map(str, c["folds"])), "" if c["complete"] else " (일부)", c["tasks"],
            c["firstPass"], "-" if base is None else base, "-" if base is None else "%+d" % (c["firstPass"] - base),
            len(c["gainedOverBase"]), len(c["lostFromBase"]),
            " ".join("%s:%s" % item for item in c["firstPassPerFold"].items()),
            ", ".join("%s %d" % item for item in c["firstOutcomes"].items())))
    out += ["",
            "- \"(일부)\"는 묶음이 빠진 조합입니다. 과제 수가 달라 다른 조합과 합계를 견줄 수 없고, \"같은 과제의 기반\"과만 견줍니다.",
            "- 조합마다 학습 시드는 하나입니다. A/A에서 학습 시드만 바꿨을 때 50개 중 %d개의 통과가 뒤집혔습니다. "
            "차이가 그 안팎이면 시드만 바꾼 것과 구별되지 않습니다." % report["noiseReference"],
            "- Java와 Python 과제는 같은 문제를 공유하므로 과제 수를 독립 표본으로 읽지 않습니다.", "",
            "## 한 축만 다른 조합끼리", "", "묶음 다섯 개가 모두 있는 조합만 넣었습니다.", ""]
    names = dict(rank="랭크", learningRate="학습률", perTask="과제당 예시", epoch="에폭")
    for axis, rows in report["pairsByAxis"].items():
        out += ["### %s" % names[axis], "", "| 나머지 조건 | 수준별 1차 통과 |", "|---|---|"]
        out += ["| %s | %s |" % (", ".join("%s %s" % (names[k], v) for k, v in row["others"].items()),
                                 ", ".join("%s → %d" % item for item in row["firstPassByLevel"].items())) for row in rows]
        out += [""] if rows else ["| (견줄 쌍 없음) | - |", ""]
    never = report["tasksNeverFirstPassedAnywhere"]
    out += ["## 어느 조합에서도 1차 통과가 없던 과제", "",
            "기반과 모든 조합(일부 조합은 판정한 묶음만)에서 1차 통과가 한 번도 없던 과제 %d개: %s" % (len(never), ", ".join(never) or "-"), ""]
    return "\n".join(out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="조합별 1차 답안을 재생 서버로 판정하고 표로 만든다")
    parser.add_argument("--root", required=True, help="sweep.py의 결과 폴더 (조합별 gen/generation.json)")
    parser.add_argument("--folds", required=True, help="build-dataset.py가 쓴 folds.json")
    parser.add_argument("--out", required=True)
    parser.add_argument("--replay-url", default="http://127.0.0.1:11600")
    parser.add_argument("--tasks-dir", default="coding-tasks-v2")
    parser.add_argument("--policy-version", default="2")
    parser.add_argument("--classpath", default="", help="비우면 run-matrix.py가 실행마다 gradle에서 얻는다")
    parser.add_argument("--parallel", type=int, default=1, help="동시에 돌릴 run-matrix.py 수")
    parser.add_argument("--dry-run", action="store_true", help="명령만 출력")
    parser.add_argument("--report-only", action="store_true", help="판정하지 않고 표만 만든다")
    args = parser.parse_args(argv)
    models = models_of(args.root)
    tasks = fold_tasks(args.folds, ROOT / args.tasks_dir if not Path(args.tasks_dir).is_absolute() else args.tasks_dir)
    failures = [] if args.report_only else judge(args, models, tasks)
    if args.dry_run:
        return 0
    report = build(args, models, tasks)
    report["failures"] = failures
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "sweep-judge.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "sweep-judge.md").write_text(text(report) + "\n", encoding="utf-8")
    print(text(report))
    return 1 if failures or report["judgedModels"] < report["models"] else 0


if __name__ == "__main__":
    sys.exit(main())
