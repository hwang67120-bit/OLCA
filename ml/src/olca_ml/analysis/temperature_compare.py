#!/usr/bin/env python3
"""온도가 다른 실험 폴더들을 모델별로 나란히 놓는다. 폴더는 읽기만 한다.

온도 0에서는 과제마다 답이 하나라 "통과/실패"만 있다. 온도를 올리고 시드를 여럿 주면 같은 과제가
시드에 따라 통과하기도 실패하기도 하므로, 통과 수의 평균과 범위, 과제별로 몇 번 통과했는지를 함께 본다.

사용:
  python3 ml/run.py analysis.temperature_compare \
      --runs t0=experiments/baseline-2026-12-11 t0.4=experiments/temperature/t04 t0.8=experiments/temperature/t08 \
      --flow off --out experiments/temperature/compare

- 이름=폴더. 이름은 표의 열 제목으로만 쓰고, 실제 온도는 각 폴더의 conditions.json과 실행 기록에서 읽어 함께 적는다.
- --flow 로 고른 흐름(기본 off)을 기억 검색 여부별로 나누어 센다.
결과(<out>): temperature-compare.md, temperature-compare.json
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from olca_ml.memory_reports import add_memory_option, write_reports
from olca_ml.domain.status import PASS_STATUSES as PASSED



def flow_of(run):
    return str(run.get("selfCheck") or "off")


def read(folder, flow, memory=False):
    folder = Path(folder)
    runs = []
    with open(folder / "runs.jsonl", encoding="utf-8") as lines:
        for line in lines:
            if line.strip():
                run = json.loads(line)
                if bool(run.get("evidence")) == memory and flow_of(run) == flow:
                    runs.append(run)
    path = folder / "conditions.json"
    conditions = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return runs, conditions


def summarize(runs):
    """모델 하나, 폴더 하나의 실행들."""
    seeds = sorted({run.get("seed") for run in runs}, key=str)
    tasks = sorted({run["taskId"] for run in runs})
    by_seed = {seed: [run for run in runs if run.get("seed") == seed] for seed in seeds}
    final = [sum(run["status"] in PASSED for run in group) for group in by_seed.values()]
    first = [sum(run["status"] == "PASS_FIRST_TRY" for run in group) for group in by_seed.values()]
    per_task = defaultdict(list)
    for run in runs:
        per_task[run["taskId"]].append(run["status"] in PASSED)
    always = sorted(task for task, seen in per_task.items() if all(seen))
    never = sorted(task for task, seen in per_task.items() if not any(seen))
    mixed = {task: "%d/%d" % (sum(seen), len(seen)) for task, seen in sorted(per_task.items())
             if any(seen) and not all(seen)}
    return dict(
        runs=len(runs), seeds=seeds, tasks=len(tasks),
        complete=all(len(group) == len(tasks) for group in by_seed.values()),
        temperatures=sorted({run.get("temperature") for run in runs}, key=str),
        finalPassPerSeed=final, firstPassPerSeed=first,
        finalPassMean=round(sum(final) / len(final), 2) if final else None,
        firstPassMean=round(sum(first) / len(first), 2) if first else None,
        statuses=dict(sorted(Counter(run["status"] for run in runs).items())),
        firstOutcomes=dict(sorted(Counter(str(run.get("firstOutcome")) for run in runs).items())),
        alwaysPass=len(always), neverPass=len(never), mixed=mixed,
        passedAtLeastOnce=len(always) + len(mixed), alwaysPassTasks=always, neverPassTasks=never)


def build(named, flow, memory=False):
    columns, models = [], []
    for name, folder in named:
        runs, conditions = read(folder, flow, memory)
        by_model = defaultdict(list)
        for run in runs:
            by_model[run["model"]].append(run)
        for model in by_model:
            if model not in models:
                models.append(model)
        columns.append(dict(
            name=name, folder=str(folder), runs=len(runs),
            conditions={key: conditions.get(key) for key in
                        ("commit", "temperature", "seeds", "ollamaVersion", "tasksDir", "policyVersion", "freshModel", "models")},
            models={model: summarize(group) for model, group in by_model.items()}))
    moved = {}
    for model in models:                       # 첫 열에서 늘 통과/늘 실패였던 과제가 다른 열에서 어떻게 됐는지
        base = columns[0]["models"].get(model)
        if not base:
            continue
        moved[model] = {}
        for column in columns[1:]:
            other = column["models"].get(model)
            if not other:
                continue
            ever = set(other["alwaysPassTasks"]) | set(other["mixed"])
            moved[model][column["name"]] = dict(
                baseNeverNowSometimes=sorted(set(base["neverPassTasks"]) & ever),
                baseAlwaysNowNotAlways=sorted(set(base["alwaysPassTasks"]) - set(other["alwaysPassTasks"])))
    return dict(flow=flow, runs=sum(c["runs"] for c in columns), columns=columns, models=models, comparedWithFirstColumn=moved)


def spread(values):
    return "-" if not values else ("%d" % values[0] if len(set(values)) == 1 and len(values) == 1
                                   else "%d~%d" % (min(values), max(values)))


def text(report):
    out = ["# 온도별 대조", "", "흐름 `%s`의 실행을 셉니다. 폴더는 읽기만 했습니다." % report["flow"], "",
           "## 폴더와 조건", "", "| 이름 | 폴더 | 실행 | 온도 | 시드 | 서버 버전 | 과제 폴더 | 정책 판 | 커밋 |", "|---|---|---:|---|---|---|---|---|---|"]
    for column in report["columns"]:
        c = column["conditions"]
        out.append("| %s | `%s` | %d | %s | %s | %s | %s | %s | %s |" % (
            column["name"], column["folder"], column["runs"], c.get("temperature"), c.get("seeds"), c.get("ollamaVersion"),
            c.get("tasksDir"), c.get("policyVersion"), str(c.get("commit"))[:7]))
    out += ["", "조건이 온도와 시드 말고도 다르면 아래 차이를 온도의 효과로만 읽을 수 없습니다.", "",
            "## 모델별", "",
            "| 모델 | 이름 | 시드 수 | 과제 | 1차 통과 평균 (범위) | 최종 통과 평균 (범위) | 늘 통과 | 가끔 통과 | 늘 실패 | 한 번이라도 통과 |",
            "|---|---|---:|---:|---|---|---:|---:|---:|---:|"]
    for model in report["models"]:
        for column in report["columns"]:
            s = column["models"].get(model)
            if not s:
                continue
            out.append("| %s | %s | %d | %d%s | %s (%s) | %s (%s) | %d | %d | %d | %d |" % (
                model, column["name"], len(s["seeds"]), s["tasks"], "" if s["complete"] else " (빠진 실행 있음)",
                s["firstPassMean"], spread(s["firstPassPerSeed"]), s["finalPassMean"], spread(s["finalPassPerSeed"]),
                s["alwaysPass"], len(s["mixed"]), s["neverPass"], s["passedAtLeastOnce"]))
    out += ["", "- 평균과 범위는 시드별 통과 수(과제 수 기준)입니다. 시드가 하나면 범위는 그 값입니다.",
            "- \"가끔 통과\"는 시드에 따라 통과와 실패가 갈린 과제입니다. 시드가 하나인 열에서는 늘 0입니다.", "",
            "## 상태별 실행 수", "", "| 모델 | 이름 | 상태별 수 | 1차 결과별 수 |", "|---|---|---|---|"]
    for model in report["models"]:
        for column in report["columns"]:
            s = column["models"].get(model)
            if s:
                out.append("| %s | %s | %s | %s |" % (model, column["name"],
                                                    ", ".join("%s %d" % item for item in s["statuses"].items()),
                                                    ", ".join("%s %d" % item for item in s["firstOutcomes"].items())))
    out += ["", "## 첫 열과 견준 과제", ""]
    first = report["columns"][0]["name"] if report["columns"] else "-"
    for model, columns in report["comparedWithFirstColumn"].items():
        for name, moved in columns.items():
            out += ["- %s, %s → %s: 늘 실패였다가 한 번이라도 통과 %d개 (%s) / 늘 통과였다가 한 번이라도 실패 %d개 (%s)" % (
                model, first, name, len(moved["baseNeverNowSometimes"]), ", ".join(moved["baseNeverNowSometimes"]) or "-",
                len(moved["baseAlwaysNowNotAlways"]), ", ".join(moved["baseAlwaysNowNotAlways"]) or "-")]
    out += ["", "## 시드에 따라 갈린 과제", "", "| 모델 | 이름 | 과제 (통과한 시드 수/시드 수) |", "|---|---|---|"]
    for model in report["models"]:
        for column in report["columns"]:
            s = column["models"].get(model)
            if s and s["mixed"]:
                out.append("| %s | %s | %s |" % (model, column["name"], ", ".join("%s %s" % item for item in s["mixed"].items())))
    return "\n".join(out) + "\n"


def named_folder(value):
    name, separator, folder = value.partition("=")
    if not separator or not name or not folder:
        raise argparse.ArgumentTypeError("이름=폴더 형식이어야 합니다: %s" % value)
    return name, folder


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="온도가 다른 실험 폴더 대조")
    parser.add_argument("--runs", required=True, nargs="+", type=named_folder, help="이름=폴더. 첫 폴더가 견줄 기준이다")
    parser.add_argument("--flow", default="off", help="셀 흐름 (기본 off)")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. 읽는 폴더 안이면 거부")
    add_memory_option(parser)
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for _, folder in args.runs:
        source = Path(folder).resolve()
        if out == source or source in out.parents:
            print("--out은 읽는 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    return write_reports(out, "temperature-compare", args.memory,
                         lambda memory: build(args.runs, args.flow, memory=memory), text)


if __name__ == "__main__":
    sys.exit(main())
