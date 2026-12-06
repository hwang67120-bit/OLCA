#!/usr/bin/env bash
# 공식 문서의 예제 코드를 모아 걸러낸 근거 자료(coding-evidence/<언어>.jsonl)를 만든다.
#
#   bash scripts/evidence/build-evidence.sh
#
# 1) 수집: scripts/evidence/sources.tsv의 공식 문서에서 코드 블록을 모은다. (이 단계만 네트워크를 쓴다)
# 2) 검사: 모은 코드를 하나씩 확인해 통과한 것만 남긴다.
#    EVIDENCE_RUNTIME=docker(기본)  네트워크가 끊긴 컨테이너 안에서 실제로 실행해 본다.
#    EVIDENCE_RUNTIME=syntax        실행하지 않고 문법만 본다. Docker가 없을 때 쓴다.
# 문서에서 받은 코드를 컨테이너 밖에서 실행하는 방법은 제공하지 않는다.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TOOL="$ROOT_DIR/scripts/evidence/evidence-tool.py"
OUT_DIR="$ROOT_DIR/coding-evidence"
RUNTIME="${EVIDENCE_RUNTIME:-docker}"
IMAGE_NAME="${VERIFY_IMAGE_NAME:-olca-verifier:local}"
PYTHON="$(command -v python3 || command -v python)"

mkdir -p "$OUT_DIR"
"$PYTHON" "$TOOL" collect "$ROOT_DIR/scripts/evidence/sources.tsv" "$OUT_DIR/candidates.jsonl"

case "$RUNTIME" in
  docker)
    docker build -q -f "$ROOT_DIR/scripts/dev/ai-verification-sandbox.Dockerfile" -t "$IMAGE_NAME" "$ROOT_DIR" > /dev/null
    docker run --rm --network none --read-only --tmpfs /tmp:exec --memory 1g --cpus 1 --pids-limit 256 \
      --user "$(id -u):$(id -g)" \
      -v "$TOOL:/tool/evidence-tool.py:ro" \
      -v "$OUT_DIR/candidates.jsonl:/in/candidates.jsonl:ro" \
      -v "$OUT_DIR:/out" \
      "$IMAGE_NAME" python3 /tool/evidence-tool.py verify /in/candidates.jsonl /out
    ;;
  syntax)
    "$PYTHON" "$TOOL" verify "$OUT_DIR/candidates.jsonl" "$OUT_DIR" --syntax-only
    ;;
  *)
    echo "EVIDENCE_RUNTIME은 docker 또는 syntax여야 합니다: $RUNTIME" >&2
    exit 2
    ;;
esac
echo "근거 자료: $OUT_DIR"
