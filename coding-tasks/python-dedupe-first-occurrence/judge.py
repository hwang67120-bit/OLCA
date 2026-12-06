"""판정 전용 파일. 답안 작성자(OLCA)에게는 보여주지 않으며 수정 대상이 아니다.

기대값은 여기에 고정된 값만 사용한다.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FUNCTION_NAME = "dedupe_keep_first"

CASES = [
    ("빈 입력", "public", [], []),
    ("원소 하나", "public", [7], [7]),
    ("모두 같은 값", "public", [4, 4, 4], [4]),
    ("중복이 없는 비정렬 입력", "public", [3, 1, 2], [3, 1, 2]),
    ("떨어져 있는 중복", "public", [3, 1, 3, 2, 1], [3, 1, 2]),
    ("음수와 0이 섞인 입력", "public", [0, -1, 0, 2, -1], [0, -1, 2]),
    ("holdout-1", "holdout", [5, 5, 1, 5, 2, 1, 9], [5, 1, 2, 9]),
    ("holdout-2", "holdout", [1000000, -1000000, 1000000], [1000000, -1000000]),
    ("holdout-3", "holdout", [2, 1, 2, 1, 2, 1], [2, 1]),
    ("holdout-4", "holdout", [9, 8, 7, 6, 5, 4, 3, 2, 1, 9], [9, 8, 7, 6, 5, 4, 3, 2, 1]),
]


def structure_violation(module):
    """답안 파일에 지정된 함수 외의 이름이 추가됐는지 확인한다."""
    extra = sorted(
        name for name in vars(module)
        if not (name.startswith("__") and name.endswith("__")) and name != FUNCTION_NAME
    )
    if extra:
        return "extra module-level names: " + ", ".join(extra)
    if not callable(getattr(module, FUNCTION_NAME, None)):
        return "missing function: " + FUNCTION_NAME
    return None


def main():
    result_path = sys.argv[1]
    import solution

    violation = structure_violation(solution)
    function = getattr(solution, FUNCTION_NAME, None)
    all_passed = violation is None
    cases = []

    for name, visibility, case_input, expected in CASES:
        values = list(case_input)
        actual_text = None
        error = None
        matched = False
        try:
            actual = function(values)
            actual_text = str(actual)
            matched = isinstance(actual, list) and actual == expected
        except BaseException as exc:  # SystemExit 등도 답안의 실행 오류로 기록한다.
            message = str(exc)
            error = type(exc).__name__ + (": " + message if message else "")
        input_mutated = values != case_input
        passed = matched and not input_mutated and error is None
        all_passed = all_passed and passed
        cases.append({
            "name": name,
            "visibility": visibility,
            "passed": passed,
            "input": str(case_input),
            "expected": str(expected),
            "actual": actual_text,
            "inputMutated": input_mutated,
            "error": error,
        })

    with open(result_path, "w", encoding="utf-8") as handle:
        json.dump(
            {"structureViolation": violation, "cases": cases, "allPassed": all_passed},
            handle,
            ensure_ascii=False,
            indent=2,
        )
        handle.write("\n")


if __name__ == "__main__":
    main()
