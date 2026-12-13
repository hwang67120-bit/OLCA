#!/usr/bin/env python3
"""한 번도 통과하지 못한 과제가 어디서 막혔는지 센다. 폴더는 읽기만 한다.

사용:
  python3 ml/run.py analysis.unsolved_tasks --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b \
      --flow select3 --out experiments/select-flow/unsolved
결과(<out>): unsolved.md, unsolved.json. 답안 본문과 기록의 detail 글은 쓰지 않는다.

- 근거 없는 실행 중 지정한 흐름만 본다. 환경 문제와 실행 오류는 뺀다.
- 모델·과제마다 시드 전체에서 통과가 0인 칸을 "못 푼 칸"으로 부른다.
- 못 푼 칸의 실행 하나하나를 끝난 모양으로 나눈다(ENDINGS). 칸은 그 실행들이 모두 사례 실패나 공개만 통과로 끝났으면
  "값이 틀림", 어느 실행의 어느 답도 사례를 돌지 못했으면 "실행된 답 없음", 아니면 "섞임"이다.
- 이 분류는 기록에 남은 판정 결과만 본 것이다. 왜 값이 틀렸는지(풀이를 모르는지, 문제를 잘못 읽었는지)는 여기서 알 수 없다.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from olca_ml.domain.status import JUDGED_STATUSES as JUDGED, PASS_STATUSES as PASSED, violation_kind

# 답이 실제로 사례를 돌았다는 뜻의 시도 결과
EXECUTED = ("PASSED", "TESTS_FAILED", "TIMEOUT", "CRASHED")

# 실행 하나가 끝난 모양. 앞의 둘은 답이 사례를 돌고 값이 틀린 것, 뒤의 셋은 형식이나 규칙에서 끝난 것
WRONG_VALUE = ("사례 실패", "공개만 통과")
BLOCKED = ("한 번도 실행 안 됨", "형식 위반", "연산 제한 위반")
ENDINGS = WRONG_VALUE + BLOCKED


def flow_of(run):
    return str(run.get("selfCheck") or "off")


def problem(task):
    return task.split("-", 1)[1]


def read(folders, flow):
    latest = {}
    for folder in folders:
        with open(Path(folder) / "runs.jsonl", encoding="utf-8") as lines:
            for line in lines:
                if line.strip():
                    run = json.loads(line)
                    if not run.get("evidence") and flow_of(run) == flow:   # 다시 기록됐으면 마지막 것
                        latest[(run["model"], run["taskId"], str(run.get("seed")))] = run
    return [run for run in latest.values() if run["status"] in JUDGED]


def ending(run):
    """통과하지 못한 실행이 끝난 모양."""
    kind = violation_kind(run)
    if kind:
        return "연산 제한 위반" if kind == "operation" else "형식 위반"
    if not any(outcome in EXECUTED for outcome in run.get("outcomes") or []):
        return "한 번도 실행 안 됨"
    if run.get("lastPublicFailed") == 0 and run.get("lastHoldoutFailed", 0) > 0:
        return "공개만 통과"
    return "사례 실패"


def ran(outcome):
    return outcome in EXECUTED


def label(runs):
    if all(ending(run) in WRONG_VALUE for run in runs):
        return "값이 틀림"
    if not any(ran(outcome) for run in runs for outcome in run.get("outcomes") or []):
        return "실행된 답 없음"
    return "섞임"


def public_failed(run, index, field):
    """그 순서의 답이 사례를 돌았을 때만 틀린 공개 사례 수. 돌지 못한 답의 0과 섞이지 않게 한다."""
    outcomes = run.get("outcomes") or []
    return run.get(field) if outcomes and ran(outcomes[index]) else None


def cell(runs):
    endings = [ending(run) for run in runs]
    return dict(
        runs=len(runs), label=label(runs), endings=dict(sorted(Counter(endings).items())),
        candidateOutcomes=dict(sorted(Counter(str(o) for run in runs for o in run.get("outcomes") or []).items())),
        candidates=sum(run.get("attempts", 0) for run in runs),
        # 실행마다 1번째 답과 마지막 답이 틀린 공개 사례 수. 그 답이 사례를 돌지 못했으면 None
        firstPublicFailed=[public_failed(run, 0, "firstPublicFailed") for run in runs],
        lastPublicFailed=[public_failed(run, -1, "lastPublicFailed") for run in runs],
        repeatedAnswerRuns=sum(bool(run.get("repeatedAnswer")) for run in runs))


def build(folders, flow):
    runs = read(folders, flow)
    groups = defaultdict(list)
    for run in runs:
        groups[(run["model"], run["taskId"])].append(run)
    models = sorted({model for model, _ in groups})
    tasks = sorted({task for _, task in groups})
    passes = {key: sum(run["status"] in PASSED for run in group) for key, group in groups.items()}
    unsolved = [dict(model=model, task=task, **cell(groups[(model, task)]))
                for model in models for task in tasks if (model, task) in groups and passes[(model, task)] == 0]
    table = [dict(task=task, **{model: "%d/%d" % (passes[(model, task)], len(groups[(model, task)])) if (model, task) in groups else "-"
                                for model in models}) for task in tasks]
    problems = sorted({problem(task) for task in tasks})
    by_problem = [dict(problem=name, **{model: "%d/%d" % (
        sum(passes[key] for key in groups if key[0] == model and problem(key[1]) == name),
        sum(len(groups[key]) for key in groups if key[0] == model and problem(key[1]) == name)) for model in models})
        for name in problems]
    return dict(folders=[str(folder) for folder in folders], flow=flow, runs=len(runs), models=models,
                seeds=sorted({str(run.get("seed")) for run in runs}),
                unsolvedByModel={model: dict(sorted(Counter(c["label"] for c in unsolved if c["model"] == model).items())) for model in models},
                unsolvedEverywhere=[task for task in tasks if all(passes.get((model, task), 0) == 0 for model in models)],
                unsolved=unsolved, passes=table, passesByProblem=by_problem)


def text(report):
    models = report["models"]
    out = ["# 못 푼 과제가 막힌 곳", "",
           "흐름 %s, 근거 없는 판정된 실행 %d회, 시드 %s. 폴더는 읽기만 했습니다." % (
               report["flow"], report["runs"], ", ".join(report["seeds"])), "",
           "## 모델별 못 푼 칸", "",
           "| 모델 | 못 푼 칸 | 값이 틀림 | 실행된 답 없음 | 섞임 |", "|---|---:|---:|---:|---:|"]
    for model in models:
        counts = report["unsolvedByModel"][model]
        out.append("| %s | %d | %d | %d | %d |" % (model, sum(counts.values()), counts.get("값이 틀림", 0),
                                                 counts.get("실행된 답 없음", 0), counts.get("섞임", 0)))
    out += ["", "모든 모델이 못 푼 과제: %s" % (", ".join(report["unsolvedEverywhere"]) or "없음"), "",
            "- \"못 푼 칸\"은 한 모델이 한 과제를 모든 시드에서 통과하지 못한 경우입니다.",
            "- \"값이 틀림\"은 그 칸의 모든 실행에서 답이 사례를 돌았고 기대값과 달랐다는 뜻입니다. 이유(풀이를 모름, 문제를 잘못 읽음)는 이 표로 알 수 없습니다.",
            "- \"실행된 답 없음\"은 그 칸의 어느 답도 사례를 돌지 못해(형식·컴파일·연산 제한) 값이 맞는지 한 번도 확인되지 않았다는 뜻입니다.",
            "- \"섞임\"은 사례를 돈 답이 있지만 규칙 위반이나 형식 문제로 끝난 실행도 있는 칸입니다.", "",
            "## 못 푼 칸마다", "",
            "| 모델 | 과제 | 분류 | 실행이 끝난 모양 | 후보별 판정 (후보 수) | 1번째 답의 틀린 공개 사례 수 | 마지막 답의 틀린 공개 사례 수 | 같은 답을 다시 낸 실행 |",
            "|---|---|---|---|---|---|---|---:|"]
    for c in report["unsolved"]:
        out.append("| %s | %s | %s | %s | %s (%d) | %s | %s | %d |" % (
            c["model"], c["task"], c["label"], ", ".join("%s %d" % item for item in c["endings"].items()),
            ", ".join("%s %d" % item for item in c["candidateOutcomes"].items()) or "-", c["candidates"],
            ", ".join("-" if n is None else str(n) for n in c["firstPublicFailed"]),
            ", ".join("-" if n is None else str(n) for n in c["lastPublicFailed"]),
            c["repeatedAnswerRuns"]))
    out += ["",
            "- 틀린 공개 사례 수는 실행마다 하나씩 적고, 그 순서의 답이 사례를 돌지 못했으면 \"-\"입니다. 기록에는 1번째와 마지막 답의 수만 있습니다.", "",
            "## 문제별 통과 (Java와 Python을 합침)", "",
            "| 문제 | %s |" % " | ".join(models), "|---|%s|" % "|".join("---:" for _ in models)]
    for row in report["passesByProblem"]:
        out.append("| %s | %s |" % (row["problem"], " | ".join(row[model] for model in models)))
    out += ["", "## 과제별 통과", "", "| 과제 | %s |" % " | ".join(models), "|---|%s|" % "|".join("---:" for _ in models)]
    for row in report["passes"]:
        out.append("| %s | %s |" % (row["task"], " | ".join(row[model] for model in models)))
    out += ["", "- 칸은 통과한 실행 수 / 판정된 실행 수입니다. Java와 Python 과제는 같은 문제를 공유하므로 독립 표본으로 읽지 않습니다.", ""]
    return "\n".join(out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="못 푼 과제가 막힌 곳")
    parser.add_argument("--runs", required=True, nargs="+", help="run_matrix 결과 폴더들")
    parser.add_argument("--flow", default="select3", help="볼 흐름. 기록의 selfCheck 값 (기본 select3)")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. 읽는 폴더 안이면 거부")
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for folder in args.runs:
        source = Path(folder).resolve()
        if out == source or source in out.parents:
            print("--out은 읽는 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    report = build(args.runs, args.flow)
    if not report["runs"]:
        print("흐름 %s의 판정된 실행이 없습니다." % args.flow, file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    (out / "unsolved.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "unsolved.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
