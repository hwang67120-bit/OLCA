# 3단계 저장 답안 조사 및 재채점

커밋 `0823ef40f0c27a807f96f774b1865d6da998b4b5`. 실행 시각 2026-12-11T03:43:46+09:00 ~ 2026-12-11T03:47:31+09:00. 판정 이미지 태그 `olca-rerun-verifier:local`, 재채점 직전 이미지 ID `sha256:78677914d2bd293990d8acee30c563e89dbbfa2891cf18ee2628f2ade932487d`.

run1·run2 실행 폴더 각각 800개. 단위 테스트 28개 및 과제 생성 검사 두 건 통과. 중단 및 재실행 없음.

## Windows 준비 명령

```text
git fetch origin claude/pensive-mendel-wqjv1v
git merge --ff-only FETCH_HEAD
git -c safe.directory=D:/Code/OLCA bundle create 'C:\Users\grim6\AppData\Local\Temp\tmp62wrntj3\stage3.bundle' HEAD '^8a74011'
scp -i C:/Users/grim6/.ssh/id_ed25519_olca -o BatchMode=yes 'C:\Users\grim6\AppData\Local\Temp\tmp62wrntj3\stage3.bundle' mycom@192.168.0.109:/tmp/olca-stage3-OXOmY6oK/stage3.bundle
```

## 노트북 실행 명령

```bash
cd /home/mycom/work/olca-rerun-h3WWDymx/code
git status --porcelain --untracked-files=no
date -Is
mktemp -d /tmp/olca-stage3-XXXXXXXX
git fetch /tmp/olca-stage3-OXOmY6oK/stage3.bundle HEAD
for f in $(git diff --name-only --diff-filter=A HEAD FETCH_HEAD); do if test -e "$f"; then test "$(git hash-object "$f")" = "$(git rev-parse "FETCH_HEAD:$f")" || { echo "$f differs"; exit 1; }; fi; done
git merge --ff-only FETCH_HEAD
git rev-parse HEAD
git status --porcelain --untracked-files=no
test -d experiments/aa-2026-12-10/run1/coding-runs && find experiments/aa-2026-12-10/run1/coding-runs -mindepth 1 -maxdepth 1 -type d | wc -l
test -d experiments/aa-2026-12-10/run2/coding-runs && find experiments/aa-2026-12-10/run2/coding-runs -mindepth 1 -maxdepth 1 -type d | wc -l
test ! -e experiments/stage3-2026-12-11/rejudge && test ! -e experiments/stage3-2026-12-11/survey
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && ./gradlew --offline -q codingClasspath > /tmp/olca-stage3-OXOmY6oK/cp.txt && cmp /tmp/olca-stage3-OXOmY6oK/cp.txt /home/mycom/work/olca-aa-ki0B7wev/cp.txt
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && /usr/bin/python3.12 -m unittest discover -s scripts/experiments -p "test_*.py"
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && /usr/bin/python3.12 scripts/coding/make-tasks.py --check
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && /usr/bin/python3.12 scripts/coding/make-tasks.py --check --specs scripts/coding/task-specs-v2.json --out coding-tasks-v2
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && /usr/bin/python3.12 scripts/experiments/survey-answers.py --records experiments/aa-2026-12-10/run1 --out experiments/stage3-2026-12-11/survey
docker image inspect olca-rerun-verifier:local --format '{{.Id}}'
export JAVA_HOME="$HOME/.sdkman/candidates/java/current" && export PATH="$JAVA_HOME/bin:$PATH" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && cp=$(sed -n 's/^CODING_CLASSPATH=//p' /tmp/olca-stage3-OXOmY6oK/cp.txt) && /usr/bin/python3.12 scripts/experiments/rejudge.py --records experiments/aa-2026-12-10/run1 --tasks-dir coding-tasks-v2 --out experiments/stage3-2026-12-11/rejudge --runtime docker --classpath "$cp"
date -Is
git status --porcelain --untracked-files=no
cat experiments/stage3-2026-12-11/survey/survey.md
cat experiments/stage3-2026-12-11/survey/survey.json
cat experiments/stage3-2026-12-11/rejudge/rejudge.md
cat experiments/stage3-2026-12-11/rejudge/rejudge.jsonl
```

## survey.md 전문

# 저장된 답안 조사 (실행 없음)

원본 기록: `experiments/aa-2026-12-10/run1`
실행 800회 · 고유 본문 316개 · 읽지 못한 result.json 0개

## 1. 동일성 비교 후보

Java: 상자에 든 정수 둘을 `==`/`!=`로 견주는 줄. Python: None·참·거짓이 아닌 값을 `is`/`is not`으로 견주는 줄. 타입 정보 없이 글자만 보고 고른 **후보**라 놓치거나 잘못 잡을 수 있습니다.

| 과제 | 통과한 고유 본문 | 그중 후보 | 후보 본문이 통과한 시도 수 | 통과 못 한 고유 본문 | 그중 후보 | 읽지 못한 본문 |
|---|---:|---:|---:|---:|---:|---:|
| java-chunk-sums | 2 | 0 | 0 | 8 | 0 | 0 |
| java-collapse-runs | 2 | 0 | 0 | 7 | 0 | 0 |
| java-count-distinct | 4 | 0 | 0 | 0 | 0 | 0 |
| java-count-greater | 3 | 0 | 0 | 0 | 0 | 0 |
| java-dedupe-first-occurrence | 3 | 0 | 0 | 3 | 0 | 0 |
| java-evens-first | 3 | 0 | 0 | 1 | 0 | 0 |
| java-has-pair-sum | 4 | 0 | 0 | 0 | 0 | 0 |
| java-insert-position | 2 | 0 | 0 | 4 | 0 | 0 |
| java-is-palindrome | 3 | 2 | 8 | 1 | 1 | 0 |
| java-is-sorted | 4 | 0 | 0 | 0 | 0 | 0 |
| java-local-peaks | 3 | 0 | 0 | 2 | 0 | 0 |
| java-longest-run | 2 | 0 | 0 | 1 | 1 | 0 |
| java-majority-value | 4 | 0 | 0 | 0 | 0 | 0 |
| java-max-adjacent-diff | 3 | 0 | 0 | 2 | 0 | 0 |
| java-most-frequent | 2 | 0 | 0 | 9 | 0 | 0 |
| java-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 |
| java-remove-value | 2 | 0 | 0 | 2 | 0 | 0 |
| java-rotate-left | 2 | 0 | 0 | 5 | 0 | 0 |
| java-running-sum | 3 | 0 | 0 | 3 | 0 | 0 |
| java-second-largest | 1 | 0 | 0 | 8 | 0 | 0 |
| java-smallest-missing-positive | 1 | 0 | 0 | 14 | 0 | 0 |
| java-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 |
| java-swap-pairs | 2 | 0 | 0 | 3 | 0 | 0 |
| java-two-sum-indices | 3 | 0 | 0 | 3 | 0 | 0 |
| java-unique-only | 3 | 0 | 0 | 6 | 0 | 0 |
| python-chunk-sums | 3 | 0 | 0 | 7 | 0 | 0 |
| python-collapse-runs | 6 | 0 | 0 | 2 | 0 | 0 |
| python-count-distinct | 4 | 0 | 0 | 3 | 0 | 1 |
| python-count-greater | 4 | 0 | 0 | 1 | 0 | 1 |
| python-dedupe-first-occurrence | 3 | 0 | 0 | 3 | 0 | 0 |
| python-evens-first | 3 | 0 | 0 | 0 | 0 | 0 |
| python-has-pair-sum | 2 | 0 | 0 | 8 | 0 | 0 |
| python-insert-position | 3 | 0 | 0 | 6 | 0 | 0 |
| python-is-palindrome | 3 | 0 | 0 | 5 | 0 | 0 |
| python-is-sorted | 4 | 0 | 0 | 3 | 0 | 0 |
| python-local-peaks | 4 | 0 | 0 | 2 | 0 | 0 |
| python-longest-run | 5 | 0 | 0 | 1 | 0 | 0 |
| python-majority-value | 2 | 0 | 0 | 3 | 0 | 0 |
| python-max-adjacent-diff | 2 | 0 | 0 | 4 | 0 | 0 |
| python-most-frequent | 2 | 0 | 0 | 5 | 0 | 0 |
| python-prefix-max | 4 | 0 | 0 | 4 | 0 | 0 |
| python-remove-value | 3 | 0 | 0 | 0 | 0 | 0 |
| python-rotate-left | 4 | 0 | 0 | 2 | 0 | 0 |
| python-running-sum | 3 | 0 | 0 | 3 | 0 | 0 |
| python-second-largest | 1 | 0 | 0 | 5 | 0 | 0 |
| python-smallest-missing-positive | 2 | 0 | 0 | 6 | 0 | 1 |
| python-sum-evens | 6 | 0 | 0 | 2 | 0 | 0 |
| python-swap-pairs | 1 | 0 | 0 | 11 | 0 | 0 |
| python-two-sum-indices | 1 | 0 | 0 | 2 | 0 | 0 |
| python-unique-only | 2 | 0 | 0 | 1 | 0 | 0 |

### 후보 본문 목록

| 과제 | 본문 SHA-256 앞 12자 | 판정별 시도 수 | 후보 줄 번호 | 예시 실행 id (시도) |
|---|---|---|---|---|
| java-is-palindrome | 311a3e2a6918 | TESTS_FAILED 14 | 4 | 20261210T104302Z-java-is-palindrome-7f4e0b (1) |
| java-is-palindrome | 76b6e65f4d92 | PASSED 4 | 6 | 20261210T091737Z-java-is-palindrome-596f55 (1) |
| java-is-palindrome | ccec4dc3771f | PASSED 4 | 9 | 20261210T075824Z-java-is-palindrome-8e6616 (1) |
| java-longest-run | 600092a90510 | TESTS_FAILED 14 | 4 | 20261210T105341Z-java-longest-run-0c7364 (1) |

## 2. 허용되지 않은 연산으로 막힌 시도

연산 이름은 정책 검사기가 남긴 글 그대로입니다. 기존 흐름에서는 규칙 위반으로, 자체 검증 흐름에서는 연산 제한으로 기록됩니다.

| 언어 | 연산 | 시도 | 실행 | 그 실행 중 최종 통과 | 과제 수 | 시도의 판정 |
|---|---|---:|---:|---:|---:|---|
| java | `java/util/Collections.rotate` | 4 | 4 | 0 | 1 | OPERATION_BLOCKED 2, RULE_VIOLATION 2 |
| java | `java/util/List.removeIf` | 4 | 4 | 1 | 1 | OPERATION_BLOCKED 2, RULE_VIOLATION 2 |
| python | `Raise` | 56 | 28 | 0 | 7 | OPERATION_BLOCKED 43, RULE_VIOLATION 13 |
| python | `ImportFrom` | 10 | 4 | 0 | 1 | OPERATION_BLOCKED 8, RULE_VIOLATION 2 |
| python | `indirect or unsupported call` | 10 | 4 | 0 | 1 | OPERATION_BLOCKED 8, RULE_VIOLATION 2 |
| python | `_` | 2 | 1 | 0 | 1 | OPERATION_BLOCKED 2 |
| python | `Try` | 1 | 1 | 0 | 1 | OPERATION_BLOCKED 1 |


## rejudge.md 전문

# 저장된 답안의 재채점

원본 기록: `experiments/aa-2026-12-10/run1`
새 과제 폴더: `coding-tasks-v2` · 기준 과제 폴더: `/home/mycom/work/olca-rerun-h3WWDymx/code/coding-tasks` · 판정 환경: docker

모델은 부르지 않았고, 저장된 본문을 그대로 넣어 1차 판정만 읽었습니다. 같은 본문은 한 번만 채점했습니다.

## 과제 버전 대조

| 과제 | 모델 요청에 들어가는 것 | 사례 수(기준 → 새) | 유지 | 삭제 | 추가 |
|---|---|---|---:|---:|---:|
| java-is-palindrome | 같음 | 10 → 15 | 10 | 0 | 5 |
| python-is-palindrome | 같음 | 10 → 15 | 10 | 0 | 5 |

모델 요청에 들어가는 것이 다르면 저장된 답안은 다른 요청에 대한 답이므로, 재채점 결과를 새 측정 대신 쓸 수 없습니다.

## 판정 변화 (고유 본문 수 / 그 본문이 나온 시도 수)

| 과제 | 원래 판정 | 새 판정 | 고유 본문 | 시도 | 동일성 비교 후보가 있는 본문 |
|---|---|---|---:|---:|---:|
| java-is-palindrome | PASSED | PASSED | 1 | 4 | 0 |
| java-is-palindrome | PASSED | TESTS_FAILED | 2 | 8 | 2 |
| java-is-palindrome | TESTS_FAILED | TESTS_FAILED | 1 | 14 | 1 |
| python-is-palindrome | PASSED | PASSED | 3 | 9 | 0 |
| python-is-palindrome | TESTS_FAILED | TESTS_FAILED | 5 | 27 | 0 |

동일성 비교 후보: Java는 상자에 든 정수 둘을 `==`/`!=`로, Python은 None·참·거짓이 아닌 값을 `is`로 견주는 줄이 있는 본문입니다. 타입 정보 없이 글자만 보고 고른 것이라 놓치거나 잘못 잡을 수 있습니다.

## 원래 통과했다가 새 버전에서 통과하지 못한 본문

| 과제 | 본문 SHA-256 앞 12자 | 새 판정 | 공개 실패 | 비공개 실패 | 원래 통과한 시도 수 | 동일성 비교 후보 줄 수 | 예시 실행 id (시도) |
|---|---|---|---:|---:|---:|---:|---|
| java-is-palindrome | 76b6e65f4d92 | TESTS_FAILED | 0 | 4 | 4 | 1 | 20261210T091737Z-java-is-palindrome-596f55 (1) |
| java-is-palindrome | ccec4dc3771f | TESTS_FAILED | 0 | 4 | 4 | 1 | 20261210T075824Z-java-is-palindrome-8e6616 (1) |

## 원래 통과하지 못했다가 새 버전에서 통과한 본문

0개. 사례를 더하기만 했다면 0이어야 합니다.

## 다시 채점하지 못한 것

재채점 중 환경 문제로 판정을 얻지 못한 본문 0개.
