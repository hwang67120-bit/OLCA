#!/usr/bin/env bash
# 답안 파일 하나를 깨끗한 환경에서 판정한다. LLM 없이 단독으로도 실행할 수 있다.
#
# 사용법: judge-attempt.sh <과제 폴더> <답안 파일> <결과 폴더>
#
# 세 단계로 나뉜다.
#   1) prepare: 본문 구간 밖이 템플릿과 같은지 확인하고, 기대값을 뺀 입력 파일을 만든다. (답안 실행 없음)
#   2) run:     답안을 실행해 반환값만 기록한다. 이 단계에는 기대값과 판정 결과 폴더가 없다.
#   3) compare: 기록을 고정된 기대값과 비교해 judge-result.json을 쓴다. (답안 실행 없음)
# 답안 코드는 2단계에서만 돌기 때문에 기대값을 읽거나 판정 결과를 직접 쓸 수 없다.
#
# 종료 코드: 0 판정 완료(통과 여부는 judge-result.json), 20 답안 컴파일/문법 오류, 30 시간 초과,
#            40 실행 기록 없음, 50 본문 구간 밖 변경, 10·90 환경 문제
#
# JUDGE_RUNTIME=docker(기본) | local
#   local은 컨테이너 없이 같은 단계를 돌리는 개발용이며 격리되지 않는다.
set -u

if [ "$#" -lt 3 ] || [ "$#" -gt 4 ]; then
  echo "Usage: $0 <task-dir> <answer-file> <out-dir>" >&2
  exit 2
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_DIR="$(cd "$1" && pwd)" || exit 2
ANSWER_FILE="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
mkdir -p "$3" && OUT_DIR="$(cd "$3" && pwd)" || exit 2
STAGE_DIR="$OUT_DIR/stage"
RUN_DIR="$OUT_DIR/run"
rm -rf "$STAGE_DIR" "$RUN_DIR" "$OUT_DIR/judge-result.json" "$OUT_DIR/stage.txt" "$OUT_DIR/stage-times.txt"
mkdir -p "$STAGE_DIR" "$RUN_DIR" || exit 90

RUNTIME="${JUDGE_RUNTIME:-docker}"
IMAGE_NAME="${VERIFY_IMAGE_NAME:-olca-verifier:local}"
DOCKERFILE="${VERIFY_DOCKERFILE:-scripts/coding/judge.Dockerfile}"
JUDGE_TOOL="$ROOT_DIR/scripts/coding/judge-tool.py"

prop() {
  sed -n "s/^$1=//p" "$TASK_DIR/task.properties" | head -n 1
}
ANSWER_NAME="$(prop answerFile)"
RUNNER_NAME="$(prop runnerFile)"
LANGUAGE="$(prop language)"

printf '%s\n' "$RUNTIME" > "$OUT_DIR/runtime.txt"

# 허용 연산 정책의 판. 1이 기본이고, 2는 Python 답안의 raise(내장 예외)를 추가로 허용한다.
export ANSWER_POLICY_VERSION="${ANSWER_POLICY_VERSION:-1}"
case "$ANSWER_POLICY_VERSION" in
  1|2) ;;
  *) echo "Unknown ANSWER_POLICY_VERSION: $ANSWER_POLICY_VERSION" >&2; exit 2 ;;
esac
printf '%s\n' "$ANSWER_POLICY_VERSION" > "$OUT_DIR/policy-version.txt"

# 진행 표시용. 판정에는 쓰이지 않는다. stage-times.txt에는 단계가 시작된 시각(epoch 밀리초)을 남긴다.
stage() {
  printf '%s\n' "$1" >> "$OUT_DIR/stage.txt"
  printf '%s %s\n' "$1" "$(date +%s%3N)" >> "$OUT_DIR/stage-times.txt"
}
trap 'printf "end %s\n" "$(date +%s%3N)" >> "$OUT_DIR/stage-times.txt"' EXIT

environment_error() {
  printf '%s\n' "$1" >> "$OUT_DIR/environment-error.log"
  exit 90
}

case "$LANGUAGE" in
  java) VERSION_COMMAND=(java -version) ;;
  python) VERSION_COMMAND=(python3 --version) ;;
  *) environment_error "Unsupported task language: $LANGUAGE" ;;
esac
SANDBOX_NAME="sandbox-$LANGUAGE.sh"
SANDBOX_SCRIPT="$ROOT_DIR/scripts/coding/$SANDBOX_NAME"

if [ ! -f "$ANSWER_FILE" ] || [ -z "$ANSWER_NAME" ] || [ -z "$RUNNER_NAME" ]; then
  environment_error "Missing answer file or task.properties entries."
fi

case "$RUNTIME" in
  local)
    {
      echo "python3 scripts/coding/judge-tool.py prepare <task> <answer> <out>/stage"
      echo "bash scripts/coding/$SANDBOX_NAME <task> <answer> <out>/stage/inputs.tsv <out>/run $ANSWER_NAME $RUNNER_NAME"
      echo "python3 scripts/coding/judge-tool.py compare <task> <out>/run/raw.tsv <out>/judge-result.json"
    } > "$OUT_DIR/command.txt"
    "${VERSION_COMMAND[@]}" > "$OUT_DIR/toolchain-version.txt" 2>&1 || environment_error "Toolchain is not available."

    stage prepare
    python3 -I -B "$JUDGE_TOOL" prepare "$TASK_DIR" "$ANSWER_FILE" "$STAGE_DIR" > "$OUT_DIR/prepare.log" 2>&1
    RC=$?
    [ "$RC" -eq 50 ] && exit 50
    [ "$RC" -eq 0 ] || { cp "$OUT_DIR/prepare.log" "$OUT_DIR/environment-error.log"; exit 90; }

    stage run
    bash "$SANDBOX_SCRIPT" "$TASK_DIR" "$ANSWER_FILE" "$STAGE_DIR/inputs.tsv" "$RUN_DIR" "$ANSWER_NAME" "$RUNNER_NAME"
    RC=$?
    [ "$RC" -eq 0 ] || exit "$RC"

    stage compare
    python3 -I -B "$JUDGE_TOOL" compare "$TASK_DIR" "$RUN_DIR/raw.tsv" "$OUT_DIR/judge-result.json" \
      > "$OUT_DIR/compare.log" 2>&1
    RC=$?
    [ "$RC" -eq 0 ] || [ "$RC" -eq 40 ] || { cp "$OUT_DIR/compare.log" "$OUT_DIR/environment-error.log"; exit 90; }
    exit "$RC"
    ;;
  docker)
    stage image
    if ! docker info > /dev/null 2> "$OUT_DIR/environment-error.log"; then
      exit 90
    fi
    # A run owns this pin. A standalone invocation owns its own output directory.
    pin="${4:-$OUT_DIR/image-id.txt}"
    if [ -n "${OLCA_JUDGE_IMAGE_ID:-}" ]; then
      [[ "$OLCA_JUDGE_IMAGE_ID" =~ ^sha256:[0-9a-f]{64}$ ]] || environment_error "Invalid requested image id."
      if [ -s "$pin" ]; then
        [ "$(cat "$pin")" = "$OLCA_JUDGE_IMAGE_ID" ] || environment_error "Pinned image id mismatch."
      else
        printf '%s\n' "$OLCA_JUDGE_IMAGE_ID" > "$pin" || exit 90
      fi
    elif [ "$#" -eq 3 ] || [ ! -s "$pin" ]; then
      iid=$(mktemp "$OUT_DIR/build-id.XXXXXX") || exit 90
      tags=(-t "$IMAGE_NAME")
      if [ -n "${JUDGE_RUN_IMAGE_TAG:-}" ]; then
        tags+=(-t "$JUDGE_RUN_IMAGE_TAG")
      fi
      if ! docker build -q --iidfile "$iid" -f "$ROOT_DIR/$DOCKERFILE" "${tags[@]}" "$ROOT_DIR" \
          > "$OUT_DIR/docker-build.log" 2>&1; then
        cp "$OUT_DIR/docker-build.log" "$OUT_DIR/environment-error.log"
        exit 90
      fi
      # Inspect the build's own result, never the concurrently mutable tag.
      image=$(docker image inspect --format '{{.Id}}' "$(cat "$iid")") || environment_error "Cannot resolve built image."
      printf '%s\n' "$image" > "$iid" && mv "$iid" "$pin" || exit 90
    fi
    IMAGE_ID=$(cat "$pin") || exit 90
    [[ "$IMAGE_ID" =~ ^sha256:[0-9a-f]{64}$ ]] || environment_error "Invalid pinned image id."
    docker image inspect "$IMAGE_ID" >/dev/null 2>&1 || environment_error "Pinned image is unavailable."
    if [ "$pin" != "$OUT_DIR/image-id.txt" ]; then
      printf '%s\n' "$IMAGE_ID" > "$OUT_DIR/image-id.txt" || exit 90
    fi
    POLICY_FILE=answer-policy.py
    [ "$LANGUAGE" = java ] && POLICY_FILE=AnswerPolicy.java

    # 검사기 캐시 자리. 실행이 이미지를 고정해 둔 경우에만 쓴다(같은 이미지, 같은 검사기 소스).
    POLICY_CACHE=""
    if [ "$LANGUAGE" = java ] && [ "$#" -eq 4 ]; then
      POLICY_SUM=$(sha256sum "$ROOT_DIR/scripts/coding/$POLICY_FILE" | cut -c1-16) || exit 90
      POLICY_CACHE="$pin.policy-classes.${IMAGE_ID#sha256:}.$POLICY_SUM"
    fi

    COMMON_ARGS=(
      run --rm
      --network none
      --read-only
      --tmpfs /tmp
      --memory 512m
      --cpus 1
      --pids-limit 256
      --user "$(id -u):$(id -g)"
    )
    PREPARE_ARGS=(
      "${COMMON_ARGS[@]}"
      -v "$TASK_DIR:/task:ro"
      -v "$JUDGE_TOOL:/tool/judge-tool.py:ro"
      -v "$ANSWER_FILE:/answer/$ANSWER_NAME:ro"
      -v "$STAGE_DIR:/stage"
      "$IMAGE_ID"
      python3 -I -B /tool/judge-tool.py prepare /task "/answer/$ANSWER_NAME" /stage
    )
    # 답안 실행 단계: 템플릿과 실행 도우미, 입력 파일만 보인다. 기대값(cases)과 결과 폴더는 마운트하지 않는다.
    # Java 허용 연산 검사기를 실행당 한 번만 컴파일한다. 답안마다 소스에서 다시 컴파일하던 것을 줄인다.
    # 답안 코드가 없는 컨테이너에서 만들고, 답안 실행 단계에는 읽기 전용으로만 보인다. 실패하면 종전처럼 소스에서 실행한다.
    POLICY_MOUNT=()
    if [ -n "$POLICY_CACHE" ]; then
      if [ ! -f "$POLICY_CACHE/AnswerPolicy.class" ]; then
        building="$POLICY_CACHE.tmp.$$"
        rm -rf "$building" && mkdir -p "$building" || exit 90
        if docker "${COMMON_ARGS[@]}" \
            -v "$ROOT_DIR/scripts/coding/$POLICY_FILE:/policy/$POLICY_FILE:ro" -v "$building:/policy-out" "$IMAGE_ID" \
            javac --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED -d /policy-out "/policy/$POLICY_FILE" \
            > "$OUT_DIR/policy-build.log" 2>&1 && [ -f "$building/AnswerPolicy.class" ]; then
          mv "$building" "$POLICY_CACHE" 2>/dev/null || rm -rf "$building"
        else
          rm -rf "$building"
        fi
      fi
      if [ -f "$POLICY_CACHE/AnswerPolicy.class" ]; then
        POLICY_MOUNT=(-v "$POLICY_CACHE:/sandbox/policy-classes:ro")
      fi
    fi
    RUN_ARGS=(
      "${COMMON_ARGS[@]}"
      "${POLICY_MOUNT[@]}"
      -e "ANSWER_POLICY_VERSION=$ANSWER_POLICY_VERSION"
      -v "$TASK_DIR/$ANSWER_NAME:/harness/$ANSWER_NAME:ro"
      -v "$TASK_DIR/$RUNNER_NAME:/harness/$RUNNER_NAME:ro"
      -v "$SANDBOX_SCRIPT:/sandbox/$SANDBOX_NAME:ro"
      -v "$ANSWER_FILE:/answer/$ANSWER_NAME:ro"
      -v "$STAGE_DIR/inputs.tsv:/stage/inputs.tsv:ro"
      -v "$ROOT_DIR/scripts/coding/$POLICY_FILE:/sandbox/$POLICY_FILE:ro"
      -v "$ROOT_DIR/scripts/coding/run-isolated.sh:/sandbox/run-isolated.sh:ro"
      -v "$ROOT_DIR/scripts/coding/run-output.py:/sandbox/run-output.py:ro"
      "$IMAGE_ID"
      bash /sandbox/run-isolated.sh "/sandbox/$SANDBOX_NAME" /harness "/answer/$ANSWER_NAME" /stage/inputs.tsv "$ANSWER_NAME" "$RUNNER_NAME"
    )
    COLLECT_ARGS=(
      "${COMMON_ARGS[@]}" -i
      -v "$ROOT_DIR/scripts/coding/run-output.py:/tool/run-output.py:ro"
      -v "$RUN_DIR:/evidence"
      "$IMAGE_ID" python3 -I -B /tool/run-output.py collect /evidence
    )
    COMPARE_ARGS=(
      "${COMMON_ARGS[@]}"
      -v "$TASK_DIR:/task:ro"
      -v "$JUDGE_TOOL:/tool/judge-tool.py:ro"
      -v "$RUN_DIR:/run-out:ro"
      -v "$OUT_DIR:/out"
      "$IMAGE_ID"
      python3 -I -B /tool/judge-tool.py compare /task /run-out/raw.tsv /out/judge-result.json
    )
    {
      printf 'docker %s\n' "${PREPARE_ARGS[*]}"
      printf 'docker %s | docker %s\n' "${RUN_ARGS[*]}" "${COLLECT_ARGS[*]}"
      printf 'docker %s\n' "${COMPARE_ARGS[*]}"
    } > "$OUT_DIR/command.txt"
    # 도구 버전은 이미지가 정한다. 실행이 이미지를 고정해 둔 경우(4번째 인자) 같은 이미지·언어의 버전을 한 번만 묻고
    # 고정 파일 옆에 적어 두었다가 다음 답안에서 그대로 쓴다. 답안마다 컨테이너를 하나 덜 띄운다.
    VERSION_CACHE=""
    [ "$#" -eq 4 ] && VERSION_CACHE="$pin.$LANGUAGE-version.${IMAGE_ID#sha256:}"
    if [ -n "$VERSION_CACHE" ] && [ -s "$VERSION_CACHE" ]; then
      cp "$VERSION_CACHE" "$OUT_DIR/toolchain-version.txt" || exit 90
    else
      docker run --rm --network none "$IMAGE_ID" "${VERSION_COMMAND[@]}" > "$OUT_DIR/toolchain-version.txt" 2>&1 || true
      if [ -n "$VERSION_CACHE" ] && [ -s "$OUT_DIR/toolchain-version.txt" ]; then
        cp "$OUT_DIR/toolchain-version.txt" "$VERSION_CACHE" || true
      fi
    fi

    stage prepare
    docker "${PREPARE_ARGS[@]}" > "$OUT_DIR/prepare.log" 2>&1
    RC=$?
    [ "$RC" -eq 50 ] && exit 50
    [ "$RC" -eq 0 ] || { cp "$OUT_DIR/prepare.log" "$OUT_DIR/environment-error.log"; exit 90; }

    stage run
    docker "${RUN_ARGS[@]}" 2> "$OUT_DIR/docker-run.log" | docker "${COLLECT_ARGS[@]}" 2>> "$OUT_DIR/docker-run.log"
    statuses=("${PIPESTATUS[@]}")
    RC=${statuses[0]}
    [ "${statuses[1]}" -eq 0 ] || { cp "$OUT_DIR/docker-run.log" "$OUT_DIR/environment-error.log"; exit 90; }
    case "$RC" in
      0) ;;
      10|20|30|40|51) exit "$RC" ;;
      *) cp "$OUT_DIR/docker-run.log" "$OUT_DIR/environment-error.log"; exit 90 ;;
    esac

    stage compare
    docker "${COMPARE_ARGS[@]}" > "$OUT_DIR/compare.log" 2>&1
    RC=$?
    [ "$RC" -eq 0 ] || [ "$RC" -eq 40 ] || { cp "$OUT_DIR/compare.log" "$OUT_DIR/environment-error.log"; exit 90; }
    exit "$RC"
    ;;
  *)
    environment_error "Unknown JUDGE_RUNTIME: $RUNTIME"
    ;;
esac
