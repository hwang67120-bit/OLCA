#!/usr/bin/env bash
# 답안 실행 단계. 격리 환경 안에서 돌며, 기대값이 없는 입력 파일만 받는다.
# 답안의 문법을 확인하고 입력마다 한 번씩 호출해 반환값을 raw.tsv에 기록할 뿐, 통과 여부는 정하지 않는다.
# 종료 코드: 0 실행 완료, 10 환경 문제, 20 답안 문법 오류, 30 시간 초과
set -u

HARNESS_DIR="$1"
ANSWER_FILE="$2"
INPUTS_FILE="$3"
RUN_DIR="$4"
ANSWER_NAME="$5"
RUNNER_NAME="$6"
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

# 1) 환경 확인: 손대지 않은 템플릿과 실행 도우미가 문법 검사를 통과하는지 본다.
cp "$HARNESS_DIR/$ANSWER_NAME" "$HARNESS_DIR/$RUNNER_NAME" "$WORK/pre/" || exit 10
(cd "$WORK/pre" && compile_check "$ANSWER_NAME" "$RUNNER_NAME") > "$RUN_DIR/preflight.log" 2>&1 || exit 10

# 2) 답안 문법 검사
cp "$ANSWER_FILE" "$WORK/src/$ANSWER_NAME" || exit 10
cp "$HARNESS_DIR/$RUNNER_NAME" "$WORK/src/" || exit 10
(cd "$WORK/src" && compile_check "$ANSWER_NAME") > "$RUN_DIR/compile.log" 2>&1 || exit 20

python3 -I -B "$(dirname "$0")/answer-policy.py" "$WORK/src/$ANSWER_NAME" "${ANSWER_POLICY_VERSION:-1}" > "$RUN_DIR/policy.log" 2>&1
status=$?
case "$status" in
  0) ;;
  51) exit 51 ;;
  *) cat "$RUN_DIR/policy.log" >> "$RUN_DIR/preflight.log"; exit 10 ;;
esac

# 3) 전체 입력 실행
rm -f "$RUN_DIR/raw.tsv"
(cd "$WORK/src" && timeout -k 2 "$RUN_TIMEOUT_SECONDS" python3 -I -B "$RUNNER_NAME" "$INPUTS_FILE" "$RUN_DIR/raw.tsv") \
  > "$RUN_DIR/run-stdout.log" 2> "$RUN_DIR/run-stderr.log"
RC=$?

if [ "$RC" -eq 124 ] || [ "$RC" -eq 137 ]; then
  exit 30
fi
[ "$RC" -eq 0 ] || exit 40
exit 0
