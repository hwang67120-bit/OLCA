"""실행 하나의 최종 상태(CodingRunResult.Status)와 그 묶음.

자바 실행기가 result.json과 runs.jsonl에 적는 이름과 같아야 한다. 상태가 늘면 여기만 고친다.
"""
PASS_FIRST_TRY = "PASS_FIRST_TRY"
PASS_AFTER_FIX = "PASS_AFTER_FIX"
PASS_SELECTED = "PASS_SELECTED"      # 후보 선택 흐름에서 2번째 이후 후보로 통과. 고친 답이 아니다
FAIL_AFTER_RETRY = "FAIL_AFTER_RETRY"
RULE_VIOLATION = "RULE_VIOLATION"
ENV_UNVERIFIABLE = "ENV_UNVERIFIABLE"
RUN_ERROR = "RUN_ERROR"              # 실행기가 결과를 내지 못함. run_matrix가 적는다

# 통과로 세는 상태. 집계와 비교는 이것을 쓴다.
PASS_STATUSES = (PASS_FIRST_TRY, PASS_AFTER_FIX, PASS_SELECTED)

# 학습 자료를 고를 때 쓰는 통과 상태. 후보 선택 흐름의 기록은 학습 자료로 쓴 적이 없어 넣지 않는다.
PASS_STATUSES_FOR_TRAINING_DATA = (PASS_FIRST_TRY, PASS_AFTER_FIX)

# 판정까지 간 상태(환경 문제와 실행 오류를 뺀 것).
JUDGED_STATUSES = PASS_STATUSES + (FAIL_AFTER_RETRY, RULE_VIOLATION)


def violation_kind(run):
    """규칙 위반을 형식 문제("format")와 연산 제한("operation")으로 나눈다. 규칙 위반이 아니면 None."""
    if run["status"] != RULE_VIOLATION:
        return None
    return "operation" if "Unsupported answer operation" in str(run.get("detail") or "") else "format"
