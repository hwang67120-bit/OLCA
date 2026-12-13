#!/usr/bin/env python3
"""길이 제한으로 끝난 응답이 어느 요청(답안·원인 분석)이었는지 실행 폴더에서 센다.

결과 폴더(runs.jsonl과 coding-runs/<실행 id>/model-requests.json)는 읽기만 하고,
결과는 --out 폴더(결과 폴더 밖)에 쓴다. 판정은 바꾸지 않는다.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from olca_ml.domain.status import PASS_STATUSES as PASSED



def kind_of(purpose):
    return str(purpose).rsplit("-", 1)[0] if "-" in str(purpose) else str(purpose)


def collect(folder):
    folder = Path(folder)
    runs = {}
    with open(folder / "runs.jsonl", encoding="utf-8") as lines:
        for line in lines:
            if line.strip():
                run = json.loads(line)
                runs[run["runId"]] = run
    rows, missing, per_run = [], [], {}
    for run_id, run in sorted(runs.items()):
        path = folder / "coding-runs" / run_id / "model-requests.json"
        if not path.is_file():
            missing.append(run_id)
            continue
        cut = 0
        for index, request in enumerate(json.loads(path.read_text(encoding="utf-8")).get("requests", [])):
            response = request.get("response")
            row = {"runId": run_id, "model": run["model"], "flow": str(run.get("selfCheck") or "off"),
                   "taskId": run["taskId"], "status": run["status"], "index": index,
                   "purpose": request.get("purpose"), "kind": kind_of(request.get("purpose")),
                   "numPredict": (request.get("options") or {}).get("num_predict"),
                   "recorded": response is not None,
                   "doneReason": (response or {}).get("doneReason"),
                   "evalCount": (response or {}).get("evalCount"),
                   "cut": (response or {}).get("doneReason") == "length"}
            cut += row["cut"]
            rows.append(row)
        per_run[run_id] = cut
    return runs, rows, missing, per_run


def build(folder):
    runs, rows, missing, per_run = collect(folder)
    by_kind = defaultdict(lambda: {"requests": 0, "recorded": 0, "cut": 0, "atLimit": 0})
    for row in rows:
        group = by_kind[(row["model"], row["flow"], row["kind"])]
        group["requests"] += 1
        group["recorded"] += row["recorded"]
        group["cut"] += row["cut"]
        group["atLimit"] += row["evalCount"] is not None and row["evalCount"] == row["numPredict"]
    outcome = defaultdict(lambda: {"runs": 0, "passed": 0})
    for run_id, cut in per_run.items():
        run = runs[run_id]
        group = outcome[(run["model"], str(run.get("selfCheck") or "off"), cut > 0)]
        group["runs"] += 1
        group["passed"] += run["status"] in PASSED
    return {"folder": str(folder), "runs": len(runs), "runsWithoutRequestFile": missing,
            "requests": len(rows),
            "byKind": [dict(model=k[0], flow=k[1], kind=k[2], **v) for k, v in sorted(by_kind.items())],
            "byRun": [dict(model=k[0], flow=k[1], hadCut=k[2], **v) for k, v in sorted(outcome.items())],
            "cutRequests": [row for row in rows if row["cut"]]}


def text(report):
    out = ["# 길이 제한으로 끝난 응답의 요청별 집계", "",
           "대상: `%s` · 실행 %d회 · 요청 %d개 · model-requests.json이 없는 실행 %d회" % (
               report["folder"], report["runs"], report["requests"], len(report["runsWithoutRequestFile"])), "",
           "## 요청 종류별", "",
           "종류는 요청의 purpose에서 시도 번호를 뗀 것입니다(answer: 답안, analysis: 원인 분석).", "",
           "| 모델 | 흐름 | 종류 | 요청 | 응답 기록 | 길이 제한으로 끝남 | 생성 토큰이 한도와 같음 |",
           "|---|---|---|---:|---:|---:|---:|"]
    for g in report["byKind"]:
        out.append("| %s | %s | %s | %d | %d | %d | %d |" % (
            g["model"], g["flow"], g["kind"], g["requests"], g["recorded"], g["cut"], g["atLimit"]))
    out += ["", "## 잘린 응답이 있던 실행과 없던 실행", "",
            "| 모델 | 흐름 | 잘린 응답 | 실행 | 최종 통과 |", "|---|---|---|---:|---:|"]
    for g in report["byRun"]:
        out.append("| %s | %s | %s | %d | %d |" % (
            g["model"], g["flow"], "있음" if g["hadCut"] else "없음", g["runs"], g["passed"]))
    out += ["", "## 잘린 요청 목록", ""]
    if report["cutRequests"]:
        out += ["| 모델 | 흐름 | 과제 | purpose | 한도 | 생성 토큰 | 실행의 최종 상태 | 실행 id |", "|---|---|---|---|---:|---:|---|---|"]
        for r in report["cutRequests"]:
            out.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                r["model"], r["flow"], r["taskId"], r["purpose"], r["numPredict"], r["evalCount"], r["status"], r["runId"]))
    else:
        out.append("없음.")
    if report["runsWithoutRequestFile"]:
        out += ["", "## model-requests.json이 없는 실행", ""] + ["- %s" % r for r in report["runsWithoutRequestFile"]]
    return "\n".join(out) + "\n"


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="길이 제한으로 끝난 응답의 요청별 집계")
    parser.add_argument("--records", required=True, help="결과 폴더(읽기만 함)")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. --records 안이면 거부")
    args = parser.parse_args(argv)
    records, out = Path(args.records).resolve(), Path(args.out).resolve()
    if out == records or records in out.parents:
        print("--out은 결과 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
        return 2
    report = build(records)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cut-requests.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "cut-requests.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
