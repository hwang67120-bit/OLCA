#!/usr/bin/env bash
# 답안 실행 단계. 격리 환경 안에서 돌며, 기대값이 없는 입력 파일만 받는다.
# 답안을 컴파일하고 입력마다 한 번씩 호출해 반환값을 raw.tsv에 기록할 뿐, 통과 여부는 정하지 않는다.
# 종료 코드: 0 실행 완료, 10 환경 문제, 20 답안 컴파일 오류, 30 시간 초과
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
mkdir -p "$WORK/answer" "$WORK/pre-src" "$WORK/pre-out" "$WORK/src" "$WORK/out" || exit 10

# 1) 환경 확인: 손대지 않은 템플릿과 실행 도우미가 컴파일되는지 본다.
# 답안이 실행까지 가지 못할 때(컴파일 실패, 허용되지 않은 연산)만 돌린다. 답안과 실행 도우미가 둘 다 컴파일됐다면
# 환경은 이미 확인된 것이고, 가지 못했을 때는 이 확인으로 환경 문제(10)를 먼저 가려 종전과 같은 종료 코드를 낸다.
preflight() {
  cp "$HARNESS_DIR/$ANSWER_NAME" "$HARNESS_DIR/$RUNNER_NAME" "$WORK/pre-src/" || return 1
  (cd "$WORK/pre-src" && javac -proc:none -encoding UTF-8 -d "$WORK/pre-out" "$ANSWER_NAME" "$RUNNER_NAME") \
    > "$RUN_DIR/preflight.log" 2>&1
}
compile_failed() {
  preflight || exit 10
  exit 20
}
echo "skipped: not needed unless a compile step fails" > "$RUN_DIR/preflight.log"

# 2) 답안 컴파일
cp "$ANSWER_FILE" "$WORK/src/$ANSWER_NAME" || exit 10
cp "$HARNESS_DIR/$RUNNER_NAME" "$WORK/src/" || exit 10
(cd "$WORK/src" && javac -proc:none -encoding UTF-8 -d "$WORK/answer" "$ANSWER_NAME") \
  > "$RUN_DIR/compile.log" 2>&1 || compile_failed

java --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED \
  "$(dirname "$0")/AnswerPolicy.java" "$WORK/answer" > "$RUN_DIR/policy.log" 2>&1
status=$?
case "$status" in
  0) ;;
  51) preflight || exit 10; exit 51 ;;   # 환경이 깨져 있으면 규칙 위반보다 환경 문제가 먼저다(종전 순서와 같게)
  *) cat "$RUN_DIR/policy.log" >> "$RUN_DIR/preflight.log"; exit 10 ;;
esac
(cd "$WORK/src" && javac -proc:none -encoding UTF-8 -sourcepath '' -cp "$WORK/answer" -d "$WORK/out" "$RUNNER_NAME") \
  >> "$RUN_DIR/compile.log" 2>&1 || compile_failed

# 3) 전체 입력 실행
rm -f "$RUN_DIR/raw.tsv"
timeout -k 2 "$RUN_TIMEOUT_SECONDS" java -Xmx256m -Dfile.encoding=UTF-8 -cp "$WORK/out:$WORK/answer" "${RUNNER_NAME%.java}" \
  "$INPUTS_FILE" "$RUN_DIR/raw.tsv" > "$RUN_DIR/run-stdout.log" 2> "$RUN_DIR/run-stderr.log"
RC=$?

if [ "$RC" -eq 124 ] || [ "$RC" -eq 137 ]; then
  exit 30
fi
[ "$RC" -eq 0 ] || exit 40
exit 0
