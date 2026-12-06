#!/usr/bin/env bash
# 답안 파일 하나를 깨끗한 환경에서 판정한다. LLM 없이 단독으로도 실행할 수 있다.
#
# 사용법: judge-attempt.sh <과제 폴더> <답안 파일> <결과 폴더>
# 종료 코드: sandbox-<언어>.sh의 코드(0/10/20/30/40) 또는 90(격리 환경을 띄우지 못함)
#
# JUDGE_RUNTIME=docker(기본) | local
#   local은 컨테이너 없이 같은 스크립트를 돌리는 개발용이며 격리되지 않는다.
set -u

if [ "$#" -ne 3 ]; then
  echo "Usage: $0 <task-dir> <answer-file> <out-dir>" >&2
  exit 2
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_DIR="$(cd "$1" && pwd)" || exit 2
ANSWER_FILE="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
mkdir -p "$3" && OUT_DIR="$(cd "$3" && pwd)" || exit 2

RUNTIME="${JUDGE_RUNTIME:-docker}"
IMAGE_NAME="${VERIFY_IMAGE_NAME:-olca-verifier:local}"
DOCKERFILE="${VERIFY_DOCKERFILE:-scripts/dev/ai-verification-sandbox.Dockerfile}"

prop() {
  sed -n "s/^$1=//p" "$TASK_DIR/task.properties" | head -n 1
}
ANSWER_NAME="$(prop answerFile)"
JUDGE_NAME="$(prop judgeFile)"
LANGUAGE="$(prop language)"

case "$LANGUAGE" in
  java) VERSION_COMMAND=(java -version) ;;
  python) VERSION_COMMAND=(python3 --version) ;;
  *)
    echo "Unsupported task language: $LANGUAGE" > "$OUT_DIR/environment-error.log"
    exit 90
    ;;
esac
SANDBOX_NAME="sandbox-$LANGUAGE.sh"
SANDBOX_SCRIPT="$ROOT_DIR/scripts/coding/$SANDBOX_NAME"

printf '%s\n' "$RUNTIME" > "$OUT_DIR/runtime.txt"

if [ ! -f "$ANSWER_FILE" ] || [ -z "$ANSWER_NAME" ] || [ -z "$JUDGE_NAME" ]; then
  echo "Missing answer file or task.properties entries." > "$OUT_DIR/environment-error.log"
  exit 90
fi

case "$RUNTIME" in
  local)
    printf 'bash scripts/coding/%s <task> <answer> <out> %s %s\n' "$SANDBOX_NAME" "$ANSWER_NAME" "$JUDGE_NAME" \
      > "$OUT_DIR/command.txt"
    "${VERSION_COMMAND[@]}" > "$OUT_DIR/toolchain-version.txt" 2>&1 || exit 90
    bash "$SANDBOX_SCRIPT" "$TASK_DIR" "$ANSWER_FILE" "$OUT_DIR" "$ANSWER_NAME" "$JUDGE_NAME"
    exit $?
    ;;
  docker)
    if ! docker info > /dev/null 2> "$OUT_DIR/environment-error.log"; then
      exit 90
    fi
    if ! docker build -q -f "$ROOT_DIR/$DOCKERFILE" -t "$IMAGE_NAME" "$ROOT_DIR" \
        > "$OUT_DIR/docker-build.log" 2>&1; then
      cp "$OUT_DIR/docker-build.log" "$OUT_DIR/environment-error.log"
      exit 90
    fi
    docker image inspect --format '{{.Id}}' "$IMAGE_NAME" > "$OUT_DIR/image-id.txt" 2>/dev/null || exit 90

    DOCKER_ARGS=(
      run --rm
      --network none
      --read-only
      --tmpfs /tmp
      --memory 512m
      --cpus 1
      --pids-limit 256
      --user "$(id -u):$(id -g)"
      -v "$TASK_DIR:/task:ro"
      -v "$SANDBOX_SCRIPT:/sandbox/$SANDBOX_NAME:ro"
      -v "$ANSWER_FILE:/answer/$ANSWER_NAME:ro"
      -v "$OUT_DIR:/out"
      "$IMAGE_NAME"
      bash "/sandbox/$SANDBOX_NAME" /task "/answer/$ANSWER_NAME" /out "$ANSWER_NAME" "$JUDGE_NAME"
    )
    printf 'docker %s\n' "${DOCKER_ARGS[*]}" > "$OUT_DIR/command.txt"

    docker "${DOCKER_ARGS[@]}" > "$OUT_DIR/docker-run.log" 2>&1
    RC=$?
    docker run --rm --network none "$IMAGE_NAME" "${VERSION_COMMAND[@]}" > "$OUT_DIR/toolchain-version.txt" 2>&1 || true
    case "$RC" in
      0|10|20|30|40) exit "$RC" ;;
      *)
        cp "$OUT_DIR/docker-run.log" "$OUT_DIR/environment-error.log"
        exit 90
        ;;
    esac
    ;;
  *)
    echo "Unknown JUDGE_RUNTIME: $RUNTIME" > "$OUT_DIR/environment-error.log"
    exit 90
    ;;
esac
