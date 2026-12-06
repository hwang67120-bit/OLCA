#!/usr/bin/env bash
# 격리 환경 안에서 실행된다. 파이썬 답안 한 개의 문법을 확인하고 판정기를 한 번 돌린다.
# 종료 코드: 0 판정 완료(통과 여부는 judge-result.json), 10 환경 문제,
#            20 답안 문법 오류, 30 시간 초과, 40 판정 결과 없이 종료
set -u

TASK_DIR="$1"
ANSWER_FILE="$2"
OUT_DIR="$3"
ANSWER_NAME="${4:-solution.py}"
JUDGE_NAME="${5:-judge.py}"
RUN_TIMEOUT_SECONDS="${JUDGE_RUN_TIMEOUT_SECONDS:-10}"

WORK="$(mktemp -d)" || exit 10
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/pre" "$WORK/src" || exit 10

compile_check() {
  python3 -I -B -c 'import sys
for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as handle:
        compile(handle.read(), path, "exec")' "$@"
}

# 1) 환경 확인: 손대지 않은 템플릿과 판정기가 문법 검사를 통과하는지 본다.
cp "$TASK_DIR/$ANSWER_NAME" "$TASK_DIR/$JUDGE_NAME" "$WORK/pre/" || exit 10
(cd "$WORK/pre" && compile_check "$ANSWER_NAME" "$JUDGE_NAME") > "$OUT_DIR/preflight.log" 2>&1 || exit 10

# 2) 답안 문법 검사
cp "$ANSWER_FILE" "$WORK/src/$ANSWER_NAME" || exit 10
cp "$TASK_DIR/$JUDGE_NAME" "$WORK/src/" || exit 10
(cd "$WORK/src" && compile_check "$ANSWER_NAME") > "$OUT_DIR/compile.log" 2>&1 || exit 20

# 3) 전체 테스트 실행
rm -f "$OUT_DIR/judge-result.json"
(cd "$WORK/src" && timeout -k 2 "$RUN_TIMEOUT_SECONDS" python3 -I -B "$JUDGE_NAME" "$OUT_DIR/judge-result.json") \
  > "$OUT_DIR/run-stdout.log" 2> "$OUT_DIR/run-stderr.log"
RC=$?

if [ "$RC" -eq 124 ] || [ "$RC" -eq 137 ]; then
  exit 30
fi
if [ ! -s "$OUT_DIR/judge-result.json" ]; then
  exit 40
fi
exit 0
