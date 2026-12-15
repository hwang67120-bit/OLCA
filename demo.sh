#!/usr/bin/env bash
# 시범 화면을 띄운다. 사용법: ./demo.sh [DemoServer 옵션...]
#   OLLAMA_URL  Ollama 주소 (기본 http://localhost:11434)
#   PORT        화면 포트 (기본 8090)
# 판정은 Docker로 한다. Docker 없이 보려면 ./demo.sh --runtime local
set -euo pipefail
cd "$(dirname "$0")"

if [ -z "${JAVA_HOME:-}" ] && [ -d "$HOME/.sdkman/candidates/java/current" ]; then
  export JAVA_HOME="$HOME/.sdkman/candidates/java/current"
  export PATH="$JAVA_HOME/bin:$PATH"
fi

OLLAMA_URL="${OLLAMA_URL:-http://localhost:11434}"
PORT="${PORT:-8090}"

echo "준비 중 (빌드 확인)..."
# 받아 둔 의존성으로 먼저 시도하고, 없을 때만 내려받는다.
CP=$(./gradlew --offline -q codingClasspath 2>/dev/null | sed -n 's/^CODING_CLASSPATH=//p') || CP=""
if [ -z "$CP" ]; then
  CP=$(./gradlew -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
fi
if [ -z "$CP" ]; then
  echo "빌드에 실패했습니다. ./gradlew codingClasspath 를 직접 돌려 오류를 확인하세요." >&2
  exit 1
fi

echo "모델 서버: $OLLAMA_URL"
echo "브라우저에서 열기: http://127.0.0.1:$PORT/   (끄기: Ctrl+C)"
exec java -cp "$CP" com.example.olca.coding.demo.DemoServer --ollama-url "$OLLAMA_URL" --port "$PORT" "$@"
