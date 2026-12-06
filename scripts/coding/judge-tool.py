#!/usr/bin/env python3
"""판정 전용 도구. 답안 코드를 실행하지 않는 단계에서만 쓴다.

prepare: 답안 파일이 템플릿의 본문 구간 밖을 바꾸지 않았는지 확인하고, 기대값을 뺀 입력 파일을 만든다.
compare: 답안 실행 단계가 남긴 기록을 고정된 기대값과 비교해 judge-result.json을 쓴다.

종료 코드: 0 완료, 40 실행 기록이 전혀 없음, 50 본문 구간 밖 변경, 그 밖은 환경 문제
"""
import json
import sys
from pathlib import Path

BODY_BEGIN = "OLCA_BODY_BEGIN"
BODY_END = "OLCA_BODY_END"


def properties(task_dir):
    values = {}
    for line in (task_dir / "task.properties").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def cases(task_dir):
    rows = []
    path = task_dir / properties(task_dir)["casesFile"]
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        name, visibility, case_input, expected = line.split("\t")
        rows.append({"name": name, "visibility": visibility, "input": case_input, "expected": expected})
    if not rows:
        raise SystemExit("no cases in " + str(path))
    return rows


def marker_line(lines, marker):
    found = [index for index, line in enumerate(lines) if marker in line]
    return found[0] if len(found) == 1 else -1


def outside_body_unchanged(template, answer):
    template_lines = template.split("\n")
    answer_lines = answer.split("\n")
    t_begin, t_end = marker_line(template_lines, BODY_BEGIN), marker_line(template_lines, BODY_END)
    a_begin, a_end = marker_line(answer_lines, BODY_BEGIN), marker_line(answer_lines, BODY_END)
    if min(t_begin, t_end) < 0 or t_end < t_begin:
        raise SystemExit("template markers are malformed")
    if min(a_begin, a_end) < 0 or a_end < a_begin:
        return False
    return (template_lines[: t_begin + 1] == answer_lines[: a_begin + 1]
            and template_lines[t_end:] == answer_lines[a_end:])


def prepare(task_dir, answer_file, stage_dir):
    template = (task_dir / properties(task_dir)["answerFile"]).read_text(encoding="utf-8")
    if not outside_body_unchanged(template, answer_file.read_text(encoding="utf-8")):
        print("answer file differs from the template outside the body markers")
        return 50
    lines = ["%d\t%s" % (index, case["input"]) for index, case in enumerate(cases(task_dir), start=1)]
    (stage_dir / "inputs.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


def read_records(raw_file):
    records = {}
    duplicated = set()
    if not raw_file.is_file():
        return records, duplicated
    for line in raw_file.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split("\t")
        if len(parts) != 4 or parts[1] not in ("ok", "error"):
            continue
        if parts[0] in records:
            duplicated.add(parts[0])
        records[parts[0]] = parts
    return records, duplicated


def compare(task_dir, raw_file, result_file):
    records, duplicated = read_records(raw_file)
    if not records:
        return 40

    results = []
    all_passed = True
    for index, case in enumerate(cases(task_dir), start=1):
        key = str(index)
        record = records.get(key)
        actual = None
        error = None
        input_mutated = False
        if record is None:
            error = "결과 없음: 이 사례를 실행하기 전에 프로그램이 종료되었습니다."
        elif key in duplicated:
            error = "결과가 여러 번 기록되었습니다."
        else:
            _, kind, value, input_after = record
            input_mutated = input_after != case["input"]
            if kind == "ok":
                actual = value
            else:
                error = value
        passed = error is None and not input_mutated and actual == case["expected"]
        all_passed = all_passed and passed
        results.append({
            "name": case["name"],
            "visibility": case["visibility"],
            "passed": passed,
            "input": case["input"],
            "expected": case["expected"],
            "actual": actual,
            "inputMutated": input_mutated,
            "error": error,
        })

    result_file.write_text(
        json.dumps({"cases": results, "allPassed": all_passed}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


def main():
    command = sys.argv[1]
    if command == "prepare":
        return prepare(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    if command == "compare":
        return compare(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    print("usage: judge-tool.py prepare|compare ...")
    return 2


if __name__ == "__main__":
    sys.exit(main())
