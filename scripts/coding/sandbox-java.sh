#!/usr/bin/env bash
# 격리 환경 안에서 실행된다. 답안 한 개를 컴파일하고 판정기를 한 번 돌린다.
# 종료 코드: 0 판정 완료(통과 여부는 judge-result.json), 10 환경 문제,
#            20 답안 컴파일 오류, 30 시간 초과, 40 판정 결과 없이 종료
set -u

TASK_DIR="$1"
ANSWER_FILE="$2"
OUT_DIR="$3"
ANSWER_NAME="${4:-Solution.java}"
JUDGE_NAME="${5:-Judge.java}"
RUN_TIMEOUT_SECONDS="${JUDGE_RUN_TIMEOUT_SECONDS:-10}"

WORK="$(mktemp -d)" || exit 10
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/pre-src" "$WORK/pre-out" "$WORK/src" "$WORK/out" || exit 10

# 1) 환경 확인: 손대지 않은 템플릿과 판정기가 컴파일되는지 본다.
cp "$TASK_DIR/$ANSWER_NAME" "$TASK_DIR/$JUDGE_NAME" "$WORK/pre-src/" || exit 10
(cd "$WORK/pre-src" && javac -encoding UTF-8 -d "$WORK/pre-out" "$ANSWER_NAME" "$JUDGE_NAME") \
  > "$OUT_DIR/preflight.log" 2>&1 || exit 10

# 2) 답안 컴파일
cp "$ANSWER_FILE" "$WORK/src/$ANSWER_NAME" || exit 10
cp "$TASK_DIR/$JUDGE_NAME" "$WORK/src/" || exit 10
(cd "$WORK/src" && javac -encoding UTF-8 -d "$WORK/out" "$ANSWER_NAME" "$JUDGE_NAME") \
  > "$OUT_DIR/compile.log" 2>&1 || exit 20

# 3) 전체 테스트 실행
rm -f "$OUT_DIR/judge-result.json"
timeout -k 2 "$RUN_TIMEOUT_SECONDS" java -Xmx256m -Dfile.encoding=UTF-8 -cp "$WORK/out" "${JUDGE_NAME%.java}" \
  "$OUT_DIR/judge-result.json" > "$OUT_DIR/run-stdout.log" 2> "$OUT_DIR/run-stderr.log"
RC=$?

if [ "$RC" -eq 124 ] || [ "$RC" -eq 137 ]; then
  exit 30
fi
if [ ! -s "$OUT_DIR/judge-result.json" ]; then
  exit 40
fi
exit 0
