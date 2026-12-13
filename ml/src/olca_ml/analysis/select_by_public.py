#!/usr/bin/env python3
"""같은 과제에 답을 여러 개 받아 공개 사례를 통과한 첫 답을 고르면 얼마나 통과하는지, 기존 기록으로 셈한다.

새로 실행하지 않는다. 시드만 다른 실행들의 첫 답 판정(firstOutcome, firstPublicFailed)을 읽어 다음을 가른다.
- 한 번도 정답이 나오지 않은 과제: 답을 더 받거나 골라도 통과할 수 없다. 모델이 풀이를 모르는 쪽의 후보다.
- 정답이 나오기도 한 과제: 모델은 풀이를 낼 수 있다. 고르는 절차(검사·검증)로 통과시킬 여지가 있다.

고르는 규칙은 공개 사례만 쓴다. 비공개 사례의 결과는 고른 뒤의 채점에만 쓴다.
후보 순서는 폴더를 준 순서, 그 안에서는 시드 오름차순이다. 근거 없는 실행, --flow 로 고른 흐름만 센다.

사용:
  python3 ml/run.py analysis.select_by_public \
      --runs t0=experiments/baseline-2026-12-11 t0.4=experiments/temperature/t04 t0.8=experiments/temperature/t08 \
      --out experiments/temperature/select
결과(<out>): select-by-public.md, select-by-public.json. 답안 본문은 읽지도 쓰지도 않는다.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from olca_ml.domain.status import PASS_STATUSES as PASSED



def read(folder, flow):
    runs = []
    with open(Path(folder) / "runs.jsonl", encoding="utf-8") as lines:
        for line in lines:
            if line.strip():
                run = json.loads(line)
                if not run.get("evidence") and str(run.get("selfCheck") or "off") == flow and run.get("status") != "RUN_ERROR":
                    runs.append(run)
    return runs


def correct(run):
    return run.get("firstOutcome") == "PASSED"


def public_ok(run):
    """첫 답이 공개 사례를 모두 통과했는가. 컴파일·형식·규칙 위반은 사례 수가 0으로 적히므로 결과로 먼저 거른다."""
    return correct(run) or (run.get("firstOutcome") == "TESTS_FAILED" and run.get("firstPublicFailed") == 0)


def pick(candidates):
    """공개 사례를 통과한 첫 후보. 없으면 None."""
    return next((run for run in candidates if public_ok(run)), None)


def summarize(runs):
    """모델 하나의 후보들. runs 는 후보 순서대로다."""
    per_task = defaultdict(list)
    for run in runs:
        per_task[run["taskId"]].append(run)
    tasks = sorted(per_task)
    most = max((len(group) for group in per_task.values()), default=0)
    curve = []
    for k in range(1, most + 1):
        chosen = [pick(per_task[task][:k]) for task in tasks]
        curve.append(dict(candidates=k, selected=sum(c is not None for c in chosen),
                          selectedPass=sum(c is not None and correct(c) for c in chosen),
                          selectedHiddenFail=sum(c is not None and not correct(c) for c in chosen),
                          anyCorrect=sum(any(correct(run) for run in per_task[task][:k]) for task in tasks)))
    never_correct = [task for task in tasks if not any(correct(run) for run in per_task[task])]
    always_correct = [task for task in tasks if all(correct(run) for run in per_task[task])]
    sometimes = {task: "%d/%d" % (sum(correct(run) for run in per_task[task]), len(per_task[task]))
                 for task in tasks if task not in never_correct and task not in always_correct}
    missed = [task for task in sometimes if not correct(pick(per_task[task]) or {})]
    return dict(
        tasks=len(tasks), runs=len(runs), candidatesPerTask=sorted({len(group) for group in per_task.values()}),
        singleFirstPassMean=round(sum(correct(run) for run in runs) / most, 2) if most else None,
        singleFinalPassMean=round(sum(run["status"] in PASSED for run in runs) / most, 2) if most else None,
        curve=curve, alwaysCorrect=len(always_correct), sometimesCorrect=sometimes, neverCorrect=never_correct,
        neverPublicOk=[task for task in tasks if not any(public_ok(run) for run in per_task[task])],
        correctExistsButNotSelected=missed)


def build(named, flow):
    columns, models = [], []
    pooled = defaultdict(list)
    for name, folder in named:
        runs = sorted(read(folder, flow), key=lambda run: (run["model"], run["taskId"], str(run.get("seed"))))
        by_model = defaultdict(list)
        for run in runs:
            by_model[run["model"]].append(run)
            pooled[run["model"]].append(run)
        models += [model for model in by_model if model not in models]
        columns.append(dict(name=name, folder=str(folder), models={m: summarize(g) for m, g in by_model.items()}))
    if len(named) > 1:
        columns.append(dict(name="+".join(name for name, _ in named), folder="(위 폴더를 준 순서로 합침)",
                            models={m: summarize(g) for m, g in pooled.items()}))
    return dict(flow=flow, models=models, columns=columns)


def text(report):
    out = ["# 공개 사례로 답 고르기 (기존 기록 셈)", "",
           "흐름 `%s`, 근거 없는 실행의 첫 답만 봅니다. 새로 실행하지 않았고 답안 본문은 읽지 않았습니다." % report["flow"], "",
           "## 모델별", "",
           "| 모델 | 이름 | 과제 | 후보 수 | 답 하나: 1차 통과 평균 | 답 하나+재시도: 최종 통과 평균 | 골라서 통과 | 골랐지만 비공개 실패 | 고를 답 없음 | 정답이 한 번이라도 나옴 | 정답이 한 번도 안 나옴 |",
           "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for model in report["models"]:
        for column in report["columns"]:
            s = column["models"].get(model)
            if not s or not s["curve"]:
                continue
            last = s["curve"][-1]
            out.append("| %s | %s | %d | %s | %s | %s | %d | %d | %d | %d | %d |" % (
                model, column["name"], s["tasks"], "·".join(map(str, s["candidatesPerTask"])), s["singleFirstPassMean"],
                s["singleFinalPassMean"], last["selectedPass"], last["selectedHiddenFail"], s["tasks"] - last["selected"],
                last["anyCorrect"], len(s["neverCorrect"])))
    out += ["",
            "- \"골라서 통과\"는 후보 순서대로 보다가 공개 사례를 모두 통과한 첫 답을 내고, 그 답이 비공개 사례까지 통과한 과제 수입니다.",
            "- \"정답이 한 번이라도 나옴\"은 고르는 절차가 완벽할 때의 상한입니다. \"골라서 통과\"와의 차이가 고르는 절차의 손실입니다.",
            "- \"답 하나+재시도\"는 기록된 흐름의 결과라 모델 호출 수가 다릅니다. 같은 비용의 비교가 아닙니다.",
            "- 후보 수가 과제마다 다르면 평균은 가장 많은 후보 수로 나눈 값이라 낮게 나옵니다.", "",
            "## 후보를 늘릴 때", "", "| 모델 | 이름 | 후보 k개까지: 골라서 통과 (정답이 나온 과제) |", "|---|---|---|"]
    for model in report["models"]:
        for column in report["columns"]:
            s = column["models"].get(model)
            if s:
                out.append("| %s | %s | %s |" % (model, column["name"], ", ".join(
                    "k=%d: %d (%d)" % (c["candidates"], c["selectedPass"], c["anyCorrect"]) for c in s["curve"])))
    out += ["", "## 과제 목록", ""]
    for model in report["models"]:
        s = report["columns"][-1]["models"].get(model)
        if s:
            out += ["### %s (%s)" % (model, report["columns"][-1]["name"]), "",
                    "- 정답이 한 번도 안 나옴 %d개: %s" % (len(s["neverCorrect"]), ", ".join(s["neverCorrect"]) or "-"),
                    "- 그중 공개 사례 통과도 없음 %d개: %s" % (len(s["neverPublicOk"]), ", ".join(s["neverPublicOk"]) or "-"),
                    "- 정답이 나오기도 함 %d개: %s" % (len(s["sometimesCorrect"]),
                                              ", ".join("%s %s" % item for item in s["sometimesCorrect"].items()) or "-"),
                    "- 정답이 있었는데 고르지 못함 %d개: %s" % (len(s["correctExistsButNotSelected"]),
                                                   ", ".join(s["correctExistsButNotSelected"]) or "-"), ""]
    out += ["## 읽을 때 주의", "",
            "- 온도 0 기록은 시드가 달라도 같은 답이므로 후보 하나로만 셉니다(폴더에 시드가 하나일 때).",
            "- 후보가 적으면 \"정답이 한 번도 안 나옴\"은 \"이 횟수 안에서는 안 나옴\"일 뿐입니다. 모델이 못 푼다는 확정이 아닙니다.",
            "- Java와 Python 과제는 같은 문제를 공유하므로 과제 수를 독립 표본으로 읽지 않습니다."]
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
    parser = argparse.ArgumentParser(description="공개 사례로 답을 고르는 절차를 기존 기록으로 셈")
    parser.add_argument("--runs", required=True, nargs="+", type=named_folder, help="이름=폴더. 준 순서가 후보 순서다")
    parser.add_argument("--flow", default="off", help="셀 흐름 (기본 off)")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. 읽는 폴더 안이면 거부")
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for _, folder in args.runs:
        source = Path(folder).resolve()
        if out == source or source in out.parents:
            print("--out은 읽는 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    report = build(args.runs, args.flow)
    out.mkdir(parents=True, exist_ok=True)
    (out / "select-by-public.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "select-by-public.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
