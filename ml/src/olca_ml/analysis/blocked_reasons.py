#!/usr/bin/env python3
"""사례를 돌지 못한 답(형식 오류, 규칙 위반, 컴파일 오류, 생성 중단)이 왜 막혔는지 사유의 종류를 센다. 폴더는 읽기만 한다.

사용:
  python3 ml/run.py analysis.blocked_reasons --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b \
      --flow select3 --out experiments/select-flow/blocked
결과(<out>): blocked.md, blocked.json.

- 근거 없는 실행 중 지정한 흐름의 판정된 실행만 본다.
- 답마다의 사유는 runs.jsonl에 없어서 <폴더>/coding-runs/<runId>/result.json 의 시도 기록(outcome, detail)을 읽는다.
- detail 글은 결과에 옮기지 않는다. 실행기가 쓰는 정해진 문장과 맞춰 종류 이름으로 바꾼다(REASONS). 맞는 것이 없으면 "기타"다.
- 연산 제한 위반은 막힌 연산의 이름만 적는다(예: 형 이름, 메서드 이름). 이름이 식별자 모양이 아니면 적지 않는다.
- 컴파일 오류는 수만 센다. 컴파일러 출력에는 답안 줄이 들어 있어 나누지 않는다.
- 답안 본문(body.txt, raw-response.txt)은 열지 않는다.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from olca_ml.analysis.unsolved_tasks import EXECUTED, read
from olca_ml.domain.status import PASS_STATUSES as PASSED, RULE_VIOLATION

# (시도 결과, detail에 들어 있는 정해진 문장, 종류 이름). 문장은 AnswerExtractor와 CodingRunner가 쓰는 것이다.
REASONS = (
    ("FORMAT_ERROR", "응답이 비어 있습니다", "형식: 응답이 비어 있음"),
    ("FORMAT_ERROR", "하나만 보내야 합니다", "형식: 코드 블록이 여러 개"),
    ("FORMAT_ERROR", "코드 블록이 닫히지 않았습니다", "형식: 코드 블록이 닫히지 않음"),
    ("FORMAT_ERROR", "코드 블록이 비어 있습니다", "형식: 코드 블록이 비어 있음"),
    ("FORMAT_ERROR", "본문 구간 밖을 답안 파일과 다르게 보냈습니다", "형식: 본문 구간 밖을 다르게 보냄"),
    ("FORMAT_ERROR", "본문 구간이 비어 있습니다", "형식: 본문 구간이 비어 있음"),
    ("FORMAT_ERROR", "닫는 중괄호를 찾지 못했습니다", "형식: 메서드의 닫는 중괄호 없음"),
    ("FORMAT_ERROR", "지정자가 빠졌습니다", "형식: 선언에서 지정자가 빠짐"),
    ("FORMAT_ERROR", "함수 본문이 비어 있습니다", "형식: 함수 본문이 비어 있음"),
    ("RULE_VIOLATION", "Unsupported answer operation", "규칙: 허용되지 않은 연산"),
    ("RULE_VIOLATION", "본문 경계 표시를 지우거나 여러 번 썼습니다", "규칙: 본문 경계 표시를 지우거나 여러 번 씀"),
    ("RULE_VIOLATION", "선언을 다른 형태로 바꿔 보냈습니다", "규칙: 고정 선언을 바꿈"),
    ("RULE_VIOLATION", "메서드 범위를 닫고 그 밖의 코드를 추가", "규칙: 메서드 범위를 닫고 코드를 추가"),
    ("OPERATION_BLOCKED", "Unsupported answer operation", "규칙: 허용되지 않은 연산"),
    ("CASE_HARDCODED", "", "공개 사례의 값을 그대로 적음"),
    ("COMPILE_ERROR", "", "컴파일 오류"),
    ("ANSWER_ABORTED", "", "모델 서버가 생성을 중단"),
)
OUTSIDE = "형식: 본문 구간 밖을 다르게 보냄"
# 본문 구간 밖이 어디서 어떻게 달랐는지. 실행기(AnswerExtractor.outsideDifference)가 쓰는 정해진 문구다.
OUTSIDE_SIDES = (
    ("시작 표시 위쪽에서 답안 파일과 다른 줄", "시작 표시 위쪽: 답안 파일에 없는 줄이 있음"),
    ("시작 표시 위쪽: 줄이 빠졌거나 순서가 다릅니다", "시작 표시 위쪽: 줄이 빠졌거나 순서가 다름"),
    ("끝 표시 아래쪽에서 답안 파일과 다른 줄", "끝 표시 아래쪽: 답안 파일에 없는 줄이 있음"),
    ("끝 표시 아래쪽: 줄이 빠졌거나 순서가 다릅니다", "끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름"),
)
OPERATION = re.compile(r"Unsupported answer operation: *([^\r\n]*)")
NAME = re.compile(r"[A-Za-z_$<>][A-Za-z0-9_$<>./]{0,79}")   # 식별자 하나 (형·메서드·문법 요소 이름)
# 정책 검사기(answer-policy.py, AnswerPolicy.java)가 이름 대신 쓰는 정해진 문구
PHRASES = ("indirect or unsupported call", "raise of unsupported exception", "function decorator",
           "unexpected module structure", "dynamic or class constant", "additional class")


def language(task):
    return task.split("-", 1)[0]


def reason(outcome, detail):
    """시도 하나의 사유 종류. 사례를 돈 답이면 None."""
    if outcome in EXECUTED:
        return None
    detail = str(detail or "")
    for expected, sentence, name in REASONS:
        if outcome == expected and sentence in detail:
            return name
    return "기타 (%s)" % outcome


def outside_sides(detail):
    """본문 구간 밖이 달랐던 자리와 모양. 한 답이 위와 아래 둘 다에 해당할 수 있다."""
    detail = str(detail or "")
    return [name for sentence, name in OUTSIDE_SIDES if sentence in detail] or ["자리를 알 수 없음"]


def operation(detail):
    """막힌 연산의 이름. 식별자 모양이 아니면 None (답안 줄이 섞였을 수 있어 적지 않는다)."""
    found = OPERATION.search(str(detail or ""))
    name = found.group(1).strip() if found else ""
    return name if name in PHRASES or NAME.fullmatch(name) else None


def attempts_of(folder, run):
    path = Path(folder) / "coding-runs" / str(run.get("runId")) / "result.json"
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("attempts") or []
    except (OSError, ValueError):
        return None


def limit_of(flow):
    found = re.fullmatch(r"(?:plan-|ex-)?select(\d+)", flow)
    return int(found.group(1)) if found else None


def build(folders, flow):
    by_model_language = defaultdict(Counter)   # (모델, 언어) → 종류별 답 수
    operations = defaultdict(Counter)          # (모델, 언어) → 막힌 연산 이름별 답 수
    by_cell = defaultdict(Counter)             # (모델, 과제) → 종류별 답 수
    outside = defaultdict(Counter)             # (모델, 언어) → 본문 구간 밖이 달랐던 자리별 답 수
    answers = Counter()                        # (모델, 언어) → 받은 답 수
    passes, runs_of = Counter(), Counter()
    stopped = defaultdict(lambda: dict(runs=0, unusedCandidates=0))   # 규칙 위반으로 끝난 실행과 못 받은 후보 수
    missing, hidden_names, total = [], 0, 0
    limit = limit_of(flow)
    for folder in folders:
        for run in read([folder], flow):
            total += 1
            model, task = run["model"], run["taskId"]
            key = (model, language(task))
            runs_of[(model, task)] += 1
            passes[(model, task)] += run["status"] in PASSED
            attempts = attempts_of(folder, run)
            if attempts is None:
                missing.append(str(run.get("runId")))
                continue
            answers[key] += len(attempts)
            if run["status"] == RULE_VIOLATION:
                stopped[model]["runs"] += 1
                stopped[model]["unusedCandidates"] += max(0, limit - len(attempts)) if limit else 0
            for attempt in attempts:
                name = reason(attempt.get("outcome"), attempt.get("detail"))
                if name is None:
                    continue
                by_model_language[key][name] += 1
                by_cell[(model, task)][name] += 1
                if name == OUTSIDE:
                    outside[key]["답"] += 1
                    outside[key].update(outside_sides(attempt.get("detail")))
                if name == "규칙: 허용되지 않은 연산":
                    blocked = operation(attempt.get("detail"))
                    hidden_names += blocked is None
                    operations[key][blocked or "(이름을 적지 않음)"] += 1
    keys = sorted(answers)
    return dict(
        folders=[str(folder) for folder in folders], flow=flow, runs=total, runsWithoutAttemptRecords=sorted(missing),
        operationNamesNotShown=hidden_names,
        byModelLanguage=[dict(model=m, language=l, answers=answers[(m, l)],
                              blocked=sum(by_model_language[(m, l)].values()),
                              reasons=dict(sorted(by_model_language[(m, l)].items()))) for m, l in keys],
        operations=[dict(model=m, language=l, names=dict(sorted(operations[(m, l)].items(), key=lambda item: (-item[1], item[0]))))
                    for m, l in keys if operations[(m, l)]],
        outsideChanged=[dict(model=m, language=l, answers=outside[(m, l)]["답"],
                             sides={k: v for k, v in sorted(outside[(m, l)].items()) if k != "답"}) for m, l in keys if outside[(m, l)]],
        stoppedByViolation=[dict(model=m, **stopped[m]) for m in sorted(stopped)],
        candidateLimit=limit,
        cells=[dict(model=m, task=t, runs=runs_of[(m, t)], passes=passes[(m, t)], reasons=dict(sorted(by_cell[(m, t)].items())))
               for m, t in sorted(by_cell)])


def text(report):
    out = ["# 사례를 돌지 못한 답의 사유", "",
           "흐름 %s, 근거 없는 판정된 실행 %d회. 폴더는 읽기만 했습니다. 시도 기록을 찾지 못한 실행 %d회." % (
               report["flow"], report["runs"], len(report["runsWithoutAttemptRecords"])), "",
           "## 모델·언어별", "", "| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |", "|---|---|---:|---:|---|"]
    for row in report["byModelLanguage"]:
        out.append("| %s | %s | %d | %d | %s |" % (row["model"], row["language"], row["answers"], row["blocked"],
                                                  ", ".join("%s %d" % item for item in row["reasons"].items()) or "-"))
    out += ["", "- \"받은 답\"은 시도 기록의 수입니다. 사례를 돈 답(통과, 사례 실패, 시간 초과)은 사유를 세지 않습니다.",
            "- 사유 이름은 실행기가 쓰는 정해진 문장에 맞춰 붙였습니다. 기록의 글 자체는 옮기지 않았습니다.", "",
            "## 막힌 연산의 이름", "", "| 모델 | 언어 | 이름별 답 수 |", "|---|---|---|"]
    for row in report["operations"]:
        out.append("| %s | %s | %s |" % (row["model"], row["language"], ", ".join("`%s` %d" % item for item in row["names"].items())))
    out += ["", "- 정책 검사기가 막은 연산의 이름입니다. 식별자 모양이 아니어서 적지 않은 것 %d개." % report["operationNamesNotShown"], "",
            "## 본문 구간 밖을 다르게 보낸 답", "", "| 모델 | 언어 | 답 | 달랐던 자리별 수 |", "|---|---|---:|---|"]
    for row in report["outsideChanged"]:
        out.append("| %s | %s | %d | %s |" % (row["model"], row["language"], row["answers"],
                                             ", ".join("%s %d" % item for item in row["sides"].items())))
    out += ["", "- 모델이 답안 파일을 표시 줄과 함께 되돌려 보냈는데 표시 밖의 줄이 답안 파일과 달랐던 답입니다. 한 답이 위쪽과 아래쪽 둘 다에 셀 수 있습니다.",
            "- 달라진 줄의 내용은 옮기지 않았습니다.", "",
            "## 규칙 위반으로 끝난 실행", "", "| 모델 | 실행 | 받지 못한 후보 |", "|---|---:|---:|"]
    for row in report["stoppedByViolation"]:
        out.append("| %s | %d | %s |" % (row["model"], row["runs"], row["unusedCandidates"] if report["candidateLimit"] else "-"))
    out += ["", "- 규칙 위반은 실행을 즉시 끝냅니다. \"받지 못한 후보\"는 후보 선택 흐름에서 그 뒤에 남아 있던 후보 수입니다.", "",
            "## 과제별 (사례를 돌지 못한 답이 있는 칸)", "", "| 모델 | 과제 | 통과 / 실행 | 사유별 수 |", "|---|---|---:|---|"]
    for row in report["cells"]:
        out.append("| %s | %s | %d/%d | %s |" % (row["model"], row["task"], row["passes"], row["runs"],
                                               ", ".join("%s %d" % item for item in row["reasons"].items())))
    out += ["", "- Java와 Python 과제는 같은 문제를 공유하므로 과제 수를 독립 표본으로 읽지 않습니다.", ""]
    return "\n".join(out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="사례를 돌지 못한 답의 사유")
    parser.add_argument("--runs", required=True, nargs="+", help="run_matrix 결과 폴더들 (coding-runs가 들어 있어야 한다)")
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
    (out / "blocked.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "blocked.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
