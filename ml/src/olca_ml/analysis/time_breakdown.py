#!/usr/bin/env python3
"""실행 시간이 어디에 드는지 나눠 센다. 폴더는 읽기만 한다.

사용:
  python3 ml/run.py analysis.time_breakdown --runs experiments/reason-first/smoke --out experiments/reason-first/smoke-time
결과(<out>): time.md, time.json. 답안과 프롬프트는 읽지 않는다.

읽는 것:
- runs.jsonl 의 seconds (실행 하나의 전체 시간. run_matrix가 실행기를 띄워 끝날 때까지 잰 값)
- <폴더>/coding-runs/<runId>/model-requests.json 의 요청별 시간
    unloadMillis   모델을 내리고 내려간 것을 확인하기까지 (--fresh-model일 때)
    requestMillis  답을 요청해 받기까지. 그 안에서 서버가 알려 준 loadMillis(모델 올리기), promptEvalMillis(프롬프트 읽기),
                   evalMillis(답 생성)
- <폴더>/coding-runs/<runId>/attempt-N/judge/stage-times.txt 의 판정 단계별 시작 시각
    image(이미지 확인·빌드, 도구 버전), prepare, run(답안 컴파일·실행), compare

"나머지"는 전체 시간에서 위 둘(모델, 판정)을 뺀 것이다: 실행기(JVM)를 띄우는 시간, 파일 쓰기 등.
시간 기록을 남기기 전의 실행은 "기록 없음"으로 세고 평균에 넣지 않는다.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from olca_ml.memory_reports import add_memory_option, write_reports

JUDGE_STAGES = ("image", "prepare", "run", "compare")
MODEL_PARTS = ("unloadMillis", "requestMillis", "loadMillis", "promptEvalMillis", "evalMillis")


def language(task):
    return task.split("-", 1)[0]


def flow_of(run):
    return str(run.get("selfCheck") or "off")


def read_runs(folder):
    latest = {}
    with open(Path(folder) / "runs.jsonl", encoding="utf-8") as lines:
        for line in lines:
            if line.strip():
                run = json.loads(line)
                latest[(run["model"], flow_of(run), bool(run.get("evidence")), run["taskId"], str(run.get("seed")))] = run
    return list(latest.values())


def model_times(run_dir):
    """요청별 시간의 합(밀리초)과 요청 수. 시간 기록이 없는 요청이 하나라도 있으면 None."""
    try:
        requests = json.loads((run_dir / "model-requests.json").read_text(encoding="utf-8")).get("requests") or []
    except (OSError, ValueError, AttributeError):
        return None
    total = dict.fromkeys(MODEL_PARTS, 0)
    for request in requests:
        if not isinstance(request, dict) or "requestMillis" not in request:
            return None
        response = request.get("response") if isinstance(request.get("response"), dict) else {}
        for part in MODEL_PARTS:
            value = request.get(part, response.get(part))
            total[part] += value if isinstance(value, (int, float)) else 0
    return dict(total, requests=len(requests))


def judge_times(run_dir):
    """판정 단계별 시간의 합(밀리초)과 판정 수. stage-times.txt가 없는 판정은 세지 않는다."""
    total = dict.fromkeys(JUDGE_STAGES, 0)
    judged = 0
    for path in sorted(run_dir.glob("attempt-*/judge/stage-times.txt")):
        marks = []
        for line in path.read_text(encoding="utf-8").splitlines():
            name, _, at = line.partition(" ")
            if at.strip().isdigit():
                marks.append((name, int(at)))
        if len(marks) < 2:
            continue
        judged += 1
        for (name, started), (_, ended) in zip(marks, marks[1:]):
            if name in total:
                total[name] += ended - started
    return dict(total, judged=judged)


def build(folders, memory=False):
    groups = defaultdict(lambda: dict(runs=0, untimed=0, seconds=0.0, answers=0, requests=0, judged=0,
                                      **dict.fromkeys(MODEL_PARTS + JUDGE_STAGES, 0)))
    for folder in folders:
        for run in read_runs(folder):
            if bool(run.get("evidence")) != memory:
                continue
            if "seconds" not in run or not run.get("runId"):
                continue
            row = groups[(run["model"], flow_of(run), language(run["taskId"]))]
            run_dir = Path(folder) / "coding-runs" / str(run["runId"])
            model, judge = model_times(run_dir), judge_times(run_dir)
            if model is None:
                row["untimed"] += 1
                continue
            row["runs"] += 1
            row["seconds"] += run["seconds"]
            row["answers"] += run.get("attempts", 0)
            row["requests"] += model["requests"]
            row["judged"] += judge["judged"]
            for part in MODEL_PARTS:
                row[part] += model[part]
            for stage in JUDGE_STAGES:
                row[stage] += judge[stage]
    rows = []
    for (model, flow, lang), row in sorted(groups.items()):
        seconds = lambda millis: round(millis / 1000.0, 1)
        model_total = row["unloadMillis"] + row["requestMillis"]
        judge_total = sum(row[stage] for stage in JUDGE_STAGES)
        rows.append(dict(
            model=model, flow=flow, language=lang, runs=row["runs"], runsWithoutTimes=row["untimed"],
            answers=row["answers"], requests=row["requests"], judged=row["judged"],
            totalSeconds=round(row["seconds"], 1), modelSeconds=seconds(model_total), judgeSeconds=seconds(judge_total),
            otherSeconds=round(row["seconds"] - (model_total + judge_total) / 1000.0, 1),
            perRequest={part: round(row[part] / 1000.0 / row["requests"], 2) if row["requests"] else None for part in MODEL_PARTS},
            perJudge={stage: round(row[stage] / 1000.0 / row["judged"], 2) if row["judged"] else None for stage in JUDGE_STAGES},
            secondsPerRun=round(row["seconds"] / row["runs"], 1) if row["runs"] else None))
    return dict(folders=[str(folder) for folder in folders], rows=rows, runs=sum(row["runs"] + row["runsWithoutTimes"] for row in rows),
                totalSeconds=round(sum(row["totalSeconds"] for row in rows), 1),
                modelSeconds=round(sum(row["modelSeconds"] for row in rows), 1),
                judgeSeconds=round(sum(row["judgeSeconds"] for row in rows), 1),
                otherSeconds=round(sum(row["otherSeconds"] for row in rows), 1),
                runsWithoutTimes=sum(row["runsWithoutTimes"] for row in rows))


def show(value):
    return "-" if value is None else str(value)


def text(report):
    whole = report["totalSeconds"] or 1
    share = lambda part: "%.0f%%" % (100.0 * part / whole)
    out = ["# 실행 시간이 드는 곳", "",
           "전체 %.1f분. 모델 %s, 판정 %s, 나머지 %s. 시간 기록이 없는 실행 %d회는 넣지 않았습니다." % (
               report["totalSeconds"] / 60, share(report["modelSeconds"]), share(report["judgeSeconds"]),
               share(report["otherSeconds"]), report["runsWithoutTimes"]), "",
           "## 모델·흐름·언어별 합계", "",
           "| 모델 | 흐름 | 언어 | 실행 | 받은 답 | 실행당 초 | 전체 초 | 모델 초 | 판정 초 | 나머지 초 |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in report["rows"]:
        out.append("| %s | %s | %s | %d | %d | %s | %s | %s | %s | %s |" % (
            row["model"], row["flow"], row["language"], row["runs"], row["answers"], show(row["secondsPerRun"]),
            row["totalSeconds"], row["modelSeconds"], row["judgeSeconds"], row["otherSeconds"]))
    out += ["", "- \"나머지\"는 전체에서 모델과 판정을 뺀 시간입니다(실행기를 띄우는 시간, 파일 쓰기 등).", "",
            "## 요청 하나에 드는 시간 (초)", "",
            "| 모델 | 흐름 | 언어 | 요청 | 모델 내리기 | 요청~응답 | 그중 모델 올리기 | 그중 프롬프트 읽기 | 그중 답 생성 |", "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for row in report["rows"]:
        per = row["perRequest"]
        out.append("| %s | %s | %s | %d | %s | %s | %s | %s | %s |" % (
            row["model"], row["flow"], row["language"], row["requests"], show(per["unloadMillis"]), show(per["requestMillis"]),
            show(per["loadMillis"]), show(per["promptEvalMillis"]), show(per["evalMillis"])))
    out += ["", "- \"모델 올리기\", \"프롬프트 읽기\", \"답 생성\"은 모델 서버가 알려 준 값이고, \"요청~응답\"은 실행기가 잰 값입니다.", "",
            "## 판정 하나에 드는 시간 (초)", "",
            "| 모델 | 흐름 | 언어 | 판정 | 이미지 확인·도구 버전 | 준비 | 답안 컴파일·실행 | 비교 |", "|---|---|---|---:|---:|---:|---:|---:|"]
    for row in report["rows"]:
        per = row["perJudge"]
        out.append("| %s | %s | %s | %d | %s | %s | %s | %s |" % (
            row["model"], row["flow"], row["language"], row["judged"], show(per["image"]), show(per["prepare"]),
            show(per["run"]), show(per["compare"])))
    out += ["", "- 형식 오류나 규칙 위반으로 실행되지 않은 답은 판정 수에 들어가지 않습니다.", ""]
    return "\n".join(out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="실행 시간이 드는 곳")
    parser.add_argument("--runs", required=True, nargs="+", help="run_matrix 결과 폴더들 (coding-runs가 들어 있어야 한다)")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. 읽는 폴더 안이면 거부")
    add_memory_option(parser)
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for folder in args.runs:
        source = Path(folder).resolve()
        if out == source or source in out.parents:
            print("--out은 읽는 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    return write_reports(out, "time", args.memory,
                         lambda memory: build(args.runs, memory=memory), text)


if __name__ == "__main__":
    sys.exit(main())
