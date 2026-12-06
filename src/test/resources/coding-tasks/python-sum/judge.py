"""실행 흐름 테스트 전용 판정기. 실제 과제와 무관하다."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CASES = [
    ("빈 입력", "public", [], 0),
    ("양수", "public", [1, 2, 3], 6),
    ("holdout-1", "holdout", [-5, 5, 10], 10),
]


def main():
    import solution

    extra = sorted(n for n in vars(solution) if not n.startswith("__") and n != "total")
    violation = "extra module-level names: " + ", ".join(extra) if extra else None
    all_passed = violation is None
    cases = []
    for name, visibility, case_input, expected in CASES:
        values = list(case_input)
        actual_text = None
        error = None
        matched = False
        try:
            actual = solution.total(values)
            actual_text = str(actual)
            matched = actual == expected
        except BaseException as exc:
            error = type(exc).__name__
        mutated = values != case_input
        passed = matched and not mutated and error is None
        all_passed = all_passed and passed
        cases.append({"name": name, "visibility": visibility, "passed": passed, "input": str(case_input),
                      "expected": str(expected), "actual": actual_text, "inputMutated": mutated, "error": error})
    with open(sys.argv[1], "w", encoding="utf-8") as handle:
        json.dump({"structureViolation": violation, "cases": cases, "allPassed": all_passed}, handle,
                  ensure_ascii=False)


if __name__ == "__main__":
    main()
