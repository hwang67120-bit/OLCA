#!/usr/bin/env python3
"""저장된 답안을 실행하지 않고 훑어, 과제·허용 규칙을 바꾸기 전에 영향 범위를 센다.

  python3 scripts/experiments/survey-answers.py --records <결과 폴더>... --out <새 폴더>

세는 것:
1. 동일성 비교 후보: Java에서 상자에 든 정수 둘을 ==/!=로, Python에서 값을 is로 견주는 본문 (과제별, 원래 판정별)
2. 허용되지 않은 연산으로 막힌 시도: 언어별·연산별 시도 수, 실행 수, 그 실행의 최종 통과 수

결과 폴더는 읽기만 한다. 보고서에는 본문을 싣지 않는다.
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import answer_scan  # noqa: E402

PASSED = ("PASS_FIRST_TRY", "PASS_AFTER_FIX")
DENIED = re.compile(r"Unsupported answer operation:\s*(.+)")


def language_of(task_id):
    return task_id.split("-", 1)[0]


def denied_operation(attempt_dir, attempt):
    """막힌 연산의 이름. 정책 검사 기록이 없으면 시도의 설명에서 찾고, 거기에도 없으면 None."""
    for name in ("judge/run/policy.log", "judge/run/preflight.log"):
        path = attempt_dir / name
        if path.is_file():
            match = DENIED.search(path.read_text(encoding="utf-8", errors="replace"))
            if match:
                return match.group(1).strip()
    match = DENIED.search(str(attempt.get("detail") or ""))
    return match.group(1).strip() if match else None


def scan(records):
    bodies, blocked, runs, unreadable = {}, [], 0, 0
    for folder in records:
        for result_file in sorted(Path(folder).glob("coding-runs/*/result.json")):
            try:
                result = json.loads(result_file.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                unreadable += 1
                continue
            runs += 1
            task = result.get("taskId") or "?"
            for attempt in result.get("attempts") or []:
                attempt_dir = result_file.parent / str(attempt.get("directory") or "")
                outcome = attempt.get("outcome")
                operation = denied_operation(attempt_dir, attempt)
                if outcome == "OPERATION_BLOCKED" or operation:
                    blocked.append({"language": language_of(task), "taskId": task, "runId": result.get("runId"),
                                    "attempt": attempt.get("attempt"), "outcome": outcome,
                                    "operation": operation or "기록 없음", "runStatus": result.get("status")})
                body_file = attempt_dir / "body.txt"
                if not body_file.is_file():
                    continue
                body = body_file.read_text(encoding="utf-8").rstrip("\n")
                key = (task, hashlib.sha256(body.encode("utf-8")).hexdigest())
                entry = bodies.setdefault(key, {"outcomes": Counter(), "example": (result.get("runId"), attempt.get("attempt")),
                                                "lines": answer_scan.identity_comparisons(task, body)})
                entry["outcomes"][outcome] += 1
    return bodies, blocked, runs, unreadable


def build(records):
    bodies, blocked, runs, unreadable = scan(records)
    per_task = defaultdict(lambda: {"passBodies": 0, "passFlagged": 0, "otherBodies": 0, "otherFlagged": 0,
                                    "passAttemptsFlagged": 0, "unparsed": 0})
    flagged = []
    for (task, digest), entry in sorted(bodies.items()):
        row = per_task[task]
        if entry["lines"] is None:
            row["unparsed"] += 1
        hit = bool(entry["lines"])
        passed = entry["outcomes"].get("PASSED", 0)
        row["passBodies" if passed else "otherBodies"] += 1
        row["passFlagged" if passed else "otherFlagged"] += hit
        row["passAttemptsFlagged"] += passed if hit else 0
        if hit:
            flagged.append({"taskId": task, "sha256": digest, "outcomes": dict(entry["outcomes"]),
                            "lines": [line for line, _ in entry["lines"]],
                            "exampleRunId": entry["example"][0], "exampleAttempt": entry["example"][1]})
    operations = defaultdict(lambda: {"attempts": 0, "runs": set(), "passedRuns": set(), "tasks": set(), "outcomes": Counter()})
    for item in blocked:
        group = operations[(item["language"], item["operation"])]
        group["attempts"] += 1
        group["runs"].add(item["runId"])
        group["tasks"].add(item["taskId"])
        group["outcomes"][item["outcome"]] += 1
        if item["runStatus"] in PASSED:
            group["passedRuns"].add(item["runId"])
    return {"records": [str(r) for r in records], "runs": runs, "unreadableResults": unreadable,
            "uniqueBodies": len(bodies),
            "identityByTask": [dict(taskId=t, **v) for t, v in sorted(per_task.items())],
            "identityBodies": flagged,
            "blockedOperations": [{"language": k[0], "operation": k[1], "attempts": v["attempts"], "runs": len(v["runs"]),
                                   "runsPassedInTheEnd": len(v["passedRuns"]), "tasks": sorted(v["tasks"]),
                                   "outcomes": dict(v["outcomes"])}
                                  for k, v in sorted(operations.items(), key=lambda kv: (kv[0][0], -kv[1]["attempts"], kv[0][1]))]}


def text(report):
    out = ["# 저장된 답안 조사 (실행 없음)", "",
           "원본 기록: %s" % ", ".join("`%s`" % r for r in report["records"]),
           "실행 %d회 · 고유 본문 %d개 · 읽지 못한 result.json %d개" % (report["runs"], report["uniqueBodies"], report["unreadableResults"]),
           "", "## 1. 동일성 비교 후보", "",
           "Java: 상자에 든 정수 둘을 `==`/`!=`로 견주는 줄. Python: None·참·거짓이 아닌 값을 `is`/`is not`으로 견주는 줄. "
           "타입 정보 없이 글자만 보고 고른 **후보**라 놓치거나 잘못 잡을 수 있습니다.", "",
           "| 과제 | 통과한 고유 본문 | 그중 후보 | 후보 본문이 통과한 시도 수 | 통과 못 한 고유 본문 | 그중 후보 | 읽지 못한 본문 |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for row in report["identityByTask"]:
        out.append("| %s | %d | %d | %d | %d | %d | %d |" % (
            row["taskId"], row["passBodies"], row["passFlagged"], row["passAttemptsFlagged"],
            row["otherBodies"], row["otherFlagged"], row["unparsed"]))
    out += ["", "### 후보 본문 목록", ""]
    if report["identityBodies"]:
        out += ["| 과제 | 본문 SHA-256 앞 12자 | 판정별 시도 수 | 후보 줄 번호 | 예시 실행 id (시도) |", "|---|---|---|---|---|"]
        for row in report["identityBodies"]:
            out.append("| %s | %s | %s | %s | %s (%s) |" % (
                row["taskId"], row["sha256"][:12],
                ", ".join("%s %d" % item for item in sorted(row["outcomes"].items())),
                ", ".join(str(n) for n in row["lines"]), row["exampleRunId"], row["exampleAttempt"]))
    else:
        out.append("없음.")
    out += ["", "## 2. 허용되지 않은 연산으로 막힌 시도", "",
            "연산 이름은 정책 검사기가 남긴 글 그대로입니다. 기존 흐름에서는 규칙 위반으로, 자체 검증 흐름에서는 연산 제한으로 기록됩니다.", "",
            "| 언어 | 연산 | 시도 | 실행 | 그 실행 중 최종 통과 | 과제 수 | 시도의 판정 |", "|---|---|---:|---:|---:|---:|---|"]
    for row in report["blockedOperations"]:
        out.append("| %s | `%s` | %d | %d | %d | %d | %s |" % (
            row["language"], row["operation"].replace("|", "\\|"), row["attempts"], row["runs"], row["runsPassedInTheEnd"],
            len(row["tasks"]), ", ".join("%s %d" % item for item in sorted(row["outcomes"].items()))))
    if not report["blockedOperations"]:
        out.append("| - | 없음 | 0 | 0 | 0 | 0 | - |")
    return "\n".join(out) + "\n"


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="저장된 답안 조사(실행 없음)")
    parser.add_argument("--records", required=True, nargs="+")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for folder in args.records:
        folder = Path(folder).resolve()
        if not (folder / "coding-runs").is_dir():
            print("coding-runs 폴더가 없습니다: %s" % folder, file=sys.stderr)
            return 2
        if out == folder or folder in out.parents:
            print("--out은 결과 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    report = build(args.records)
    out.mkdir(parents=True, exist_ok=True)
    (out / "survey.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "survey.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
