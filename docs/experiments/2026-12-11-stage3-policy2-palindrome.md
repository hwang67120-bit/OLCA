# 정책 2판 재채점 및 java-is-palindrome v2 실행

커밋 `6cd1a11fa3141c74a3f09c440efdda8ed7f1dd74`. Windows Ollama `0.40.21`. 노트북 Docker 판정 태그 `olca-rerun-verifier:local`. 준비 시 이미지 ID `sha256:d019bdaeb7c7b05017e834d27616558e385f12eecb6b86090ce131bef55e7b1d`. 실제 판정 이미지 목록은 palindrome-v2/summary.json에 기록됐다.

준비 시작 2026-12-11T04:31:01+09:00, 재채점 확인 종료 2026-12-11T04:34:23+09:00. 2단계 시작 2026-12-11T04:34:58+09:00, 종료 2026-12-11T04:45:55+09:00. Codex가 별도로 실행한 GPU 작업 없음. 모델 호출 범위 확인 후 지정된 행렬 명령을 한 번 실행했다. 재채점·행렬 재실행 없음.

## 모델 및 과제 조건

```json
{
  "models": {
    "qwen2.5": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
    "qwen2.5:3b": "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b",
    "llama3.2:3b": "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72",
    "gemma2:2b": "8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7"
  },
  "tasksDir": "coding-tasks-v2",
  "policyVersion": "1",
  "taskDigests": {
    "java-is-palindrome": "a68a7124d0116f93b73e1a188bd6bcc2093f1beeb75f76a2a1c27d5fdd2b26a7"
  }
}
```

## 명령

```text
git fetch origin claude/pensive-mendel-wqjv1v
git merge --ff-only FETCH_HEAD
git bundle create <Windows 임시 폴더>/src.bundle HEAD ^0823ef4
scp -i C:/Users/grim6/.ssh/id_ed25519_olca -o BatchMode=yes <Windows 임시 폴더>/src.bundle mycom@192.168.0.109:/tmp/olca-policy2-wa6qZLhk/src.bundle
cd /home/mycom/work/olca-rerun-h3WWDymx/code
git status --porcelain --untracked-files=no
git fetch /tmp/olca-policy2-wa6qZLhk/src.bundle HEAD
git merge --ff-only FETCH_HEAD
git rev-parse HEAD
find experiments/aa-2026-12-10/run1/coding-runs -mindepth 1 -maxdepth 1 -type d | wc -l
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && ./gradlew --offline -q codingClasspath > /tmp/olca-policy2-wa6qZLhk/cp.txt && cmp /tmp/olca-policy2-wa6qZLhk/cp.txt /home/mycom/work/olca-aa-ki0B7wev/cp.txt
curl -fsS http://192.168.0.6:11434/api/version
curl -fsS http://192.168.0.6:11434/api/tags
docker image inspect olca-rerun-verifier:local --format '{{.Id}}'
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 -m unittest discover -s scripts/experiments -p "test_*.py"
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 scripts/coding/make-tasks.py --check
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 scripts/coding/make-tasks.py --check --specs scripts/coding/task-specs-v2.json --out coding-tasks-v2
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && cp=$(sed -n 's/^CODING_CLASSPATH=//p' /tmp/olca-policy2-wa6qZLhk/cp.txt) && /usr/bin/python3.12 scripts/experiments/rejudge.py --records experiments/aa-2026-12-10/run1 --tasks-dir coding-tasks --out experiments/stage3-2026-12-11/rejudge-policy2 --runtime docker --policy-version 2 --only-outcomes OPERATION_BLOCKED,RULE_VIOLATION --classpath "$cp"
find experiments/stage3-2026-12-11/rejudge-policy2/work -name policy-version.txt -exec cat {} + | sort | uniq -c
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && cp=$(sed -n 's/^CODING_CLASSPATH=//p' /tmp/olca-policy2-wa6qZLhk/cp.txt) && /usr/bin/python3.12 scripts/experiments/run-matrix.py --out experiments/stage3-2026-12-11/palindrome-v2 --tasks-dir coding-tasks-v2 --tasks java-is-palindrome --models qwen2.5,qwen2.5:3b,llama3.2:3b,gemma2:2b --evidence off --self-check off,retry3,basic,diagnose --fresh-model --temperature 0 --seeds 101 --runtime docker --classpath "$cp" --ollama-url http://192.168.0.6:11434
```

## policy-version.txt 집계

```text
29 2
```

## rejudge.md 전문

# 저장된 답안의 재채점

원본 기록: `experiments/aa-2026-12-10/run1`
새 과제 폴더: `coding-tasks` · 기준 과제 폴더: `/home/mycom/work/olca-rerun-h3WWDymx/code/coding-tasks` · 판정 환경: docker · 허용 연산 정책 2판 · 고른 원래 판정: OPERATION_BLOCKED,RULE_VIOLATION

모델은 부르지 않았고, 저장된 본문을 그대로 넣어 1차 판정만 읽었습니다. 같은 본문은 한 번만 채점했습니다.

## 과제 버전 대조

| 과제 | 모델 요청에 들어가는 것 | 사례 수(기준 → 새) | 유지 | 삭제 | 추가 |
|---|---|---|---:|---:|---:|
| java-chunk-sums | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-collapse-runs | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-count-distinct | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-count-greater | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-dedupe-first-occurrence | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-evens-first | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-has-pair-sum | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-insert-position | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-is-palindrome | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-is-sorted | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-local-peaks | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-longest-run | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-majority-value | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-max-adjacent-diff | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-most-frequent | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-prefix-max | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-remove-value | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-rotate-left | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-running-sum | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-second-largest | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-smallest-missing-positive | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-sum-evens | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-swap-pairs | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-two-sum-indices | 같음 | 10 → 10 | 10 | 0 | 0 |
| java-unique-only | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-chunk-sums | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-collapse-runs | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-count-distinct | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-count-greater | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-dedupe-first-occurrence | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-evens-first | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-has-pair-sum | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-insert-position | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-is-palindrome | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-is-sorted | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-local-peaks | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-longest-run | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-majority-value | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-max-adjacent-diff | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-most-frequent | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-prefix-max | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-remove-value | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-rotate-left | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-running-sum | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-second-largest | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-smallest-missing-positive | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-sum-evens | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-swap-pairs | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-two-sum-indices | 같음 | 10 → 10 | 10 | 0 | 0 |
| python-unique-only | 같음 | 10 → 10 | 10 | 0 | 0 |

모델 요청에 들어가는 것이 다르면 저장된 답안은 다른 요청에 대한 답이므로, 재채점 결과를 새 측정 대신 쓸 수 없습니다.

## 판정 변화 (고유 본문 수 / 그 본문이 나온 시도 수)

| 과제 | 원래 판정 | 새 판정 | 고유 본문 | 시도 | 동일성 비교 후보가 있는 본문 |
|---|---|---|---:|---:|---:|
| java-rotate-left | OPERATION_BLOCKED | RULE_VIOLATION | 1 | 2 | 0 |
| java-rotate-left | RULE_VIOLATION | RULE_VIOLATION | 1 | 2 | 0 |
| java-smallest-missing-positive | OPERATION_BLOCKED | RULE_VIOLATION | 1 | 2 | 0 |
| java-smallest-missing-positive | RULE_VIOLATION | RULE_VIOLATION | 1 | 2 | 0 |
| python-dedupe-first-occurrence | OPERATION_BLOCKED | TESTS_FAILED | 1 | 2 | 0 |
| python-dedupe-first-occurrence | RULE_VIOLATION | TESTS_FAILED | 1 | 1 | 0 |
| python-has-pair-sum | OPERATION_BLOCKED | TESTS_FAILED | 1 | 8 | 0 |
| python-has-pair-sum | RULE_VIOLATION | TESTS_FAILED | 1 | 2 | 0 |
| python-insert-position | OPERATION_BLOCKED | RULE_VIOLATION | 1 | 1 | 0 |
| python-insert-position | OPERATION_BLOCKED | TESTS_FAILED | 1 | 2 | 0 |
| python-insert-position | RULE_VIOLATION | TESTS_FAILED | 1 | 2 | 0 |
| python-majority-value | OPERATION_BLOCKED | RULE_VIOLATION | 2 | 8 | 0 |
| python-majority-value | RULE_VIOLATION | RULE_VIOLATION | 1 | 2 | 0 |
| python-most-frequent | OPERATION_BLOCKED | RULE_VIOLATION | 1 | 8 | 0 |
| python-most-frequent | RULE_VIOLATION | RULE_VIOLATION | 1 | 2 | 0 |
| python-running-sum | OPERATION_BLOCKED | PASSED | 1 | 4 | 0 |
| python-running-sum | OPERATION_BLOCKED | TESTS_FAILED | 1 | 2 | 0 |
| python-running-sum | RULE_VIOLATION | PASSED | 1 | 2 | 0 |
| python-second-largest | OPERATION_BLOCKED | PASSED | 1 | 8 | 0 |
| python-second-largest | OPERATION_BLOCKED | TESTS_FAILED | 4 | 8 | 0 |
| python-second-largest | RULE_VIOLATION | PASSED | 1 | 2 | 0 |
| python-second-largest | RULE_VIOLATION | TESTS_FAILED | 1 | 2 | 0 |
| python-smallest-missing-positive | OPERATION_BLOCKED | RULE_VIOLATION | 1 | 2 | 0 |
| python-swap-pairs | OPERATION_BLOCKED | TESTS_FAILED | 1 | 1 | 0 |
| python-two-sum-indices | OPERATION_BLOCKED | TESTS_FAILED | 1 | 8 | 0 |
| python-two-sum-indices | RULE_VIOLATION | TESTS_FAILED | 1 | 2 | 0 |

동일성 비교 후보: Java는 상자에 든 정수 둘을 `==`/`!=`로, Python은 None·참·거짓이 아닌 값을 `is`로 견주는 줄이 있는 본문입니다. 타입 정보 없이 글자만 보고 고른 것이라 놓치거나 잘못 잡을 수 있습니다.

## 원래 통과했다가 새 버전에서 통과하지 못한 본문

없음.

## 원래 통과하지 못했다가 새 버전에서 통과한 본문

2개. 사례를 더하기만 했다면 0이어야 하고, 허용 연산을 넓혔다면 막혔던 본문이 여기에 나옵니다.

| 과제 | 본문 SHA-256 앞 12자 | 원래 판정별 시도 수 | 예시 실행 id (시도) |
|---|---|---|---|
| python-running-sum | cc030a731b32 | OPERATION_BLOCKED 4, RULE_VIOLATION 2 | 20261210T101348Z-python-running-sum-8e2140 (2) |
| python-second-largest | bf5a9bb0701c | OPERATION_BLOCKED 8, RULE_VIOLATION 2 | 20261210T120102Z-python-second-largest-10842c (1) |

## 다시 채점하지 못한 것

재채점 중 환경 문제로 판정을 얻지 못한 본문 0개.
- 건너뜀 · body.txt 없음: 8
- 건너뜀 · 고른 판정을 받은 적 없는 본문: 297
- 건너뜀 · 채점되지 않은 시도(FORMAT_ERROR): 104


## summary.md 전문

# 코딩 과제 실험 결과

"1차 통과"와 "최종 통과"의 분모는 환경 문제와 실행 오류(마지막 열)를 뺀 전체 실행입니다. 규칙 위반도 분모에 들어갑니다.
"1차 통과"는 재시도 없이 통과한 비율, "최종 통과"는 고친 뒤까지 포함한 비율입니다. 기존 흐름은 한 번, 자체 검증은 정해진 수정 횟수(기본 3번)까지 고칩니다.
"형식 위반"은 고정 선언을 바꾸거나 경계 표시를 없애 즉시 중단된 실행, "연산 제한 위반"은 허용되지 않은 연산을 써서 그대로 끝난 실행입니다.
자체 검증에서는 연산이 차단돼도 고칠 기회가 있어 여기에 들어가지 않습니다. 차단된 시도가 있었던 실행은 "답안이 어디까지 갔는지" 표에서 셉니다.
재시도로 넘어간 형식 오류는 "형식 위반"에 들어가지 않습니다. 아래 "답안이 어디까지 갔는지" 표에서 따로 셉니다.
"실행된 답안 중 통과"는 형식 위반으로 즉시 중단된 실행만 분모에서 뺀 최종 통과율입니다. 형식 오류나 연산 차단만 반복해 테스트가 한 번도 돌지 않은 실행은 분모에 남습니다.
테스트가 한 번이라도 돈 실행만 분모로 한 값은 "답안이 어디까지 갔는지" 표의 "테스트가 돈 실행 중 통과"입니다.
"재시도에서 같은 답"은 실패 내용을 받고도 이전과 같은 본문을 다시 낸 실행 수입니다.

## 실험 조건과 완료 건수

- 시험한 커밋: 6cd1a11fa3141c74a3f09c440efdda8ed7f1dd74
- 모델 digest: 845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e, 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b, a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72, 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7
- 시드: 101 (온도 0)
- 모델 요청마다 모델을 새로 올린 실행: 16회 / 16회 (올리지 않은 실행은 직전 요청에 따라 응답이 달라질 수 있습니다)
- 판정 환경: docker · 판정 이미지 id 16가지(시도마다 새로 만든 이미지의 id라 실행마다 다릅니다. 목록은 summary.json)
- 기록된 실행 16회 중 집계 대상 실행 16회(답안 실행 전에 중단된 규칙 위반 포함), 제외 0회(환경 문제·실행 오류. 사유는 맨 아래)
- 예상 실행 목록: 실행할 때 기록한 예상 실행 목록
- 예상 실행 16회 = 완료 16 + 제외 0 + 누락 0. 예상 목록에 없는 기록(계획 밖) 0회.
- 같은 조건이 두 번 이상 기록된 경우 0건(마지막 기록을 씀. 목록은 맨 아래와 summary.json)
- 모델 요청 37개 중 응답 기록 37개: 서버가 종료 사유를 준 응답 37개, 그중 길이 제한으로 끝난 응답 0개, 빈 응답 0개. 컨텍스트 크기를 지정한 요청 0개(나머지는 서버 기본값). 판정에는 반영하지 않은 기록입니다.
- 모델에 실제로 나간 요청의 시드가 설정한 시드와 같음을 실행마다 확인했습니다(model-requests.json).

## 조건별 요약

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 재시도 3회 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 재시도 3회 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5 | 근거 없음 | 전체 | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | 전체 | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | 근거 없음 | 전체 | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | 전체 | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | 전체 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |

## 언어별: 통과율의 두 분모와 통과하지 못한 이유

언어마다 허용 연산과 형식 규칙이 달라, 통과율만으로 언어를 비교하면 풀이의 차이와 규칙의 차이가 섞입니다. "전체 통과"의 분모는 집계 대상 전체, "규칙 위반을 뺀 통과"의 분모는 거기서 규칙 위반으로 끝난 실행을 뺀 것입니다. 뒤의 열은 통과하지 못한 실행이 마지막 시도에서 막힌 곳입니다. "사례 실패"에는 값이 달랐던 경우와 사례 안에서 예외가 난 경우가 함께 들어 있고, 이 표의 기록만으로는 둘을 나눌 수 없습니다.

| 모델 | 근거 | 언어 | 전체 통과 | 규칙 위반을 뺀 통과 | 컴파일 오류 | 실행 중단(시간 초과·비정상 종료) | 사례 실패(값 불일치·사례 안의 예외) | 형식 | 연산 제한 | 확인 불가 |
|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 재시도 3회 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 1 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | java | 1/1 (100%) | 1/1 (100%) | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | java | 0/1 (0%) | 0/1 (0%) | 0 | 0 | 1 | 0 | 0 | 0 |

## 실행이 끝난 길

"형식 오류 후 통과"는 1차 응답이 형식 오류라 실행되지 않았고 재시도에서 통과한 실행입니다.
"고쳐서 통과"는 1차가 판정에서 실패한 뒤 본문을 고쳐 비공개 사례까지 통과한 실행입니다.
"같은 본문 반복 후 실패"는 실패 내용을 받고도 같은 본문을 다시 보내 실패한 실행입니다.

| 모델 | 근거 | 1차 통과 | 형식 오류 후 통과 | 고쳐서 통과 | 같은 본문 반복 후 실패 | 고쳤지만 실패 | 형식 오류 후 실패 | 형식 오류만 반복 | 규칙 위반 | 연산 제한 위반 | 공개 사례만 통과 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | 근거 없음 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 재시도 3회 | 근거 없음 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b | 근거 없음 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 | 근거 없음 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | 근거 없음 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |

## 답안이 어디까지 갔는지

"형식 오류를 겪은 실행"은 어느 시도에서든 응답이 형식 오류로 실행되지 않은 적이 있는 실행입니다(뒤에 통과한 것 포함).
"연산이 차단된 적 있는 실행"은 자체 검증에서 허용되지 않은 연산 때문에 실행되지 않은 시도가 있었던 실행입니다(뒤에 통과한 것 포함).
"답안 테스트가 돈 실행"은 답안이 한 번이라도 판정 사례로 실행된 실행입니다. 나머지는 풀이를 재지 못했습니다.

| 모델 | 근거 | 집계 대상 | 형식 오류를 겪은 실행 | 연산이 차단된 적 있는 실행 | 답안 테스트가 돈 실행 | 근거 예제가 들어간 실행 | 최종 통과 | 테스트가 돈 실행 중 통과 |
|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| gemma2:2b · 자체 검증 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| gemma2:2b · 재시도 3회 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| llama3.2:3b | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| llama3.2:3b · 자체 검증 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| llama3.2:3b · 재시도 3회 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| qwen2.5 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 1 | 1/1 (100%) |
| qwen2.5 · 자체 검증 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 1 | 1/1 (100%) |
| qwen2.5 · 자체 검증+방향+원인 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 1 | 1/1 (100%) |
| qwen2.5 · 재시도 3회 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 1 | 1/1 (100%) |
| qwen2.5:3b | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | 1 | 0 | 0 | 1 | 0 | 0 | 0/1 (0%) |

## 시드별 요약

| 모델 | 시드 | 근거 | 1차 통과 | 최종 통과 | 제외 |
|---|---|---|---|---|---|
| gemma2:2b | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| gemma2:2b · 자체 검증 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| gemma2:2b · 재시도 3회 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| llama3.2:3b | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| llama3.2:3b · 자체 검증 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| llama3.2:3b · 재시도 3회 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| qwen2.5 | 101 | 근거 없음 | 1/1 (100%) | 1/1 (100%) | 0 |
| qwen2.5 · 자체 검증 | 101 | 근거 없음 | 1/1 (100%) | 1/1 (100%) | 0 |
| qwen2.5 · 자체 검증+방향+원인 | 101 | 근거 없음 | 1/1 (100%) | 1/1 (100%) | 0 |
| qwen2.5 · 재시도 3회 | 101 | 근거 없음 | 1/1 (100%) | 1/1 (100%) | 0 |
| qwen2.5:3b | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| qwen2.5:3b · 자체 검증 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |
| qwen2.5:3b · 재시도 3회 | 101 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 0 |

## 자체 검증 있음과 없음 비교

같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 "비교 대상" 조건과 짝지었습니다. 자체 검증은 제출 전에 답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.
"재시도 N회"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 자체 검증을 이 조건과 짝지은 줄이 "더 많이 고쳐서"가 아닌 차이를 보여 줍니다.
"+방향"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, "+원인"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.

"짝"은 양쪽 모두 집계 대상인 수입니다. 한쪽만 기록된 조건과, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝은 뒤의 세 열에 따로 적습니다.

| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 | 조건만 기록 | 비교 대상만 기록 | 제외된 짝 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b · 재시도 3회 | gemma2:2b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 재시도 3회 | gemma2:2b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | gemma2:2b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | gemma2:2b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | gemma2:2b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | gemma2:2b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | gemma2:2b · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | gemma2:2b · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | gemma2:2b · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | gemma2:2b · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | llama3.2:3b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | llama3.2:3b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | llama3.2:3b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | llama3.2:3b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | llama3.2:3b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | llama3.2:3b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | llama3.2:3b · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | llama3.2:3b · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | llama3.2:3b · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | llama3.2:3b · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | qwen2.5 | 근거 없음 | 1 | 1차 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | qwen2.5 | 근거 없음 | 1 | 최종 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | qwen2.5 | 근거 없음 | 1 | 1차 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | qwen2.5 | 근거 없음 | 1 | 최종 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | qwen2.5 | 근거 없음 | 1 | 1차 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | qwen2.5 | 근거 없음 | 1 | 최종 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | qwen2.5 · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | qwen2.5 · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | qwen2.5 · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증+방향+원인 | qwen2.5 · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | qwen2.5:3b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | qwen2.5:3b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | qwen2.5:3b | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | qwen2.5:3b | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | qwen2.5:3b · 재시도 3회 | 근거 없음 | 1 | 1차 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | qwen2.5:3b · 재시도 3회 | 근거 없음 | 1 | 최종 통과 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

- gemma2:2b · 재시도 3회 (비교 대상 gemma2:2b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 재시도 3회 (비교 대상 gemma2:2b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- gemma2:2b · 자체 검증+방향+원인 (비교 대상 gemma2:2b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 자체 검증+방향+원인 (비교 대상 gemma2:2b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- gemma2:2b · 자체 검증+방향+원인 (비교 대상 gemma2:2b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 자체 검증+방향+원인 (비교 대상 gemma2:2b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 재시도 3회 (비교 대상 llama3.2:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- llama3.2:3b · 재시도 3회 (비교 대상 llama3.2:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 자체 검증+방향+원인 (비교 대상 llama3.2:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- llama3.2:3b · 자체 검증+방향+원인 (비교 대상 llama3.2:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 자체 검증+방향+원인 (비교 대상 llama3.2:3b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- llama3.2:3b · 자체 검증+방향+원인 (비교 대상 llama3.2:3b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5 · 재시도 3회 (비교 대상 qwen2.5) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5 · 재시도 3회 (비교 대상 qwen2.5) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5 · 자체 검증 (비교 대상 qwen2.5) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5 · 자체 검증 (비교 대상 qwen2.5) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5 · 자체 검증+방향+원인 (비교 대상 qwen2.5) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5 · 자체 검증+방향+원인 (비교 대상 qwen2.5) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5 · 자체 검증 (비교 대상 qwen2.5 · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5 · 자체 검증 (비교 대상 qwen2.5 · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5 · 자체 검증+방향+원인 (비교 대상 qwen2.5 · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5 · 자체 검증+방향+원인 (비교 대상 qwen2.5 · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5:3b · 재시도 3회 (비교 대상 qwen2.5:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5:3b · 재시도 3회 (비교 대상 qwen2.5:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5:3b · 자체 검증+방향+원인 (비교 대상 qwen2.5:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5:3b · 자체 검증+방향+원인 (비교 대상 qwen2.5:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5:3b · 자체 검증+방향+원인 (비교 대상 qwen2.5:3b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5:3b · 자체 검증+방향+원인 (비교 대상 qwen2.5:3b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

## 과제별 결과

| 과제 | gemma2:2b · 근거 없음 | gemma2:2b · 자체 검증 · 근거 없음 | gemma2:2b · 자체 검증+방향+원인 · 근거 없음 | gemma2:2b · 재시도 3회 · 근거 없음 | llama3.2:3b · 근거 없음 | llama3.2:3b · 자체 검증 · 근거 없음 | llama3.2:3b · 자체 검증+방향+원인 · 근거 없음 | llama3.2:3b · 재시도 3회 · 근거 없음 | qwen2.5 · 근거 없음 | qwen2.5 · 자체 검증 · 근거 없음 | qwen2.5 · 자체 검증+방향+원인 · 근거 없음 | qwen2.5 · 재시도 3회 · 근거 없음 | qwen2.5:3b · 근거 없음 | qwen2.5:3b · 자체 검증 · 근거 없음 | qwen2.5:3b · 자체 검증+방향+원인 · 근거 없음 | qwen2.5:3b · 재시도 3회 · 근거 없음 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-is-palindrome | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
