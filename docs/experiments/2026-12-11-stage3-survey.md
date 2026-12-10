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

## Claude의 해석

2026-12-11에 덧붙였습니다. 위 본문은 Codex가 쓴 그대로입니다.

### `is-palindrome` 새 버전: 의도대로 갈랐다

| 확인할 것 | 결과 |
|---|---|
| 정상 답안이 계속 통과하는가 | 통과 본문 6개 중 4개 유지(Java 1, Python 3). 탈락한 2개는 둘 다 동일성 비교 후보 |
| 알려진 오답이 탈락하는가 | Java의 동일성 비교 후보 통과 본문 2개가 모두 탈락. 새 비공개 사례 5개 중 4개에서 실패(같은 값이 든 참 사례 4개) |
| 통과하지 못하던 본문이 통과하게 됐는가 | 0개 |
| 모델 요청에 들어가는 것 | 두 과제 모두 같음 |

탈락한 두 본문의 출처:

| 모델 | 흐름 | 원래 | 새 버전의 1차 판정 |
|---|---|---|---|
| llama3.2:3b | 네 흐름 모두 | 1차 통과 | 비공개 4개 실패 |
| qwen2.5:3b | 네 흐름 모두 | 1차 통과 | 비공개 4개 실패 |
| qwen2.5 | 네 흐름 모두 | 1차 통과 | 통과 유지 |

- 새 버전 기준으로 `java-is-palindrome`의 1차 통과는 llama3.2:3b와 qwen2.5:3b에서 각각 1개 줄어듭니다(25 → 24, 28 → 27). 기존 수치에는 틀린 답 1개씩이 통과로 들어가 있었습니다.
- **최종 통과가 어떻게 되는지는 이 재채점으로 알 수 없습니다.** 실제 실행에서는 1차가 떨어지면 피드백과 재시도가 이어지는데, 재채점은 1차 판정만 읽습니다. 다만 실패하는 곳이 비공개 사례뿐이라, 자체 검증 흐름에서는 공개 사례를 다 통과한 답으로 확정되어 그대로 실패할 것이고, 기존 흐름에서는 "비공개 사례 4개 실패"만 듣고 고쳐야 합니다. 확정하려면 이 과제만 새 버전으로 돌려야 합니다(16회).
- Python 쪽은 통과 본문 3개가 모두 유지됐고 `is`로 견준 본문은 없었습니다.

### 다른 과제로 넓힐 것인가

이 기록(네 모델, 온도 0)에서 다른 Java 과제의 통과 본문 가운데 동일성 비교 후보는 **0개**입니다. 후보가 나온 것은 `java-is-palindrome`(3개)과 `java-longest-run`의 통과하지 못한 본문 1개뿐입니다.

- 지금 가진 답안으로는 다른 과제에서 같은 문제로 통과한 사례가 보이지 않습니다. 넓힐 근거가 이 자료에는 없습니다.
- 한계: 후보 규칙은 글자만 봅니다(`Integer` 변수와 `get` 같은 호출끼리의 비교). 놓친 것이 있을 수 있고, 다른 모델이나 온도에서는 다른 답이 나옵니다. "없다"가 아니라 "이 기록에서 이 규칙으로는 보이지 않았다"입니다.
- 값 비교가 핵심인 과제(`longest-run`, `collapse-runs`, `majority-value`, `most-frequent`, `count-distinct` 등)에 127을 넘는 같은 값 사례를 예방 차원에서 더할지는 따로 정할 일입니다. 더해도 모델이 보는 것은 바뀌지 않습니다.

### 막힌 연산: 사실상 Python의 `raise` 하나

| 언어 | 연산 | 시도 | 실행 | 그 실행 중 최종 통과 | 과제 |
|---|---|---:|---:|---:|---|
| python | `Raise` | 56 | 28 | 0 | 7개 |
| python | `ImportFrom` | 10 | 4 | 0 | most-frequent |
| python | 허용 목록 밖 호출 | 10 | 4 | 0 | majority-value |
| python | `_` 이름, `Try` | 3 | 2 | 0 | 2개 |
| java | `Collections.rotate` | 4 | 4 | 0 | rotate-left |
| java | `List.removeIf` | 4 | 4 | 1 | smallest-missing-positive |

- Python에서 막힌 시도 79개 중 56개가 `raise`이고, Java는 합쳐 8개입니다. 점검에서 꼽은 언어별 차이 목록 가운데 실제 기록에서 점수에 걸린 것은 `raise`가 대부분입니다.
- `raise`로 막힌 실행 28회는 한 번도 통과로 끝나지 못했습니다. 조사표는 연산별 수를 모델별로 나누지 않아 `raise`만의 모델별 수는 이 자료에 없습니다. 해당 7개 과제에서 막힌 Python 실행은 llama3.2:3b, qwen2.5:3b, gemma2:2b에서 나왔고 qwen2.5에는 없습니다.
- Java는 `throw`가 허용되고 Python은 `raise`가 막혀 있습니다. 같은 요구사항에 같은 방식으로 답했을 때 Python만 규칙 위반이 됩니다. 언어 간 통과율을 견줄 때 이 차이가 섞입니다.
- `raise`를 허용했다면 그 답이 통과했을지는 **알 수 없습니다.** 막힌 답안은 실행된 적이 없습니다. 예외를 던지는 것 자체는 요구사항 위반이 아니지만, 요구사항이 정한 반환값 대신 예외를 던지는 답이라면 풀려도 테스트에서 떨어집니다. 허용 규칙만 바꿔 저장된 본문을 재채점하면 모델 호출 없이 셀 수 있습니다.

### 판단표

| 항목 | 결론 | 근거 | 남은 확인 |
|---|---|---|---|
| `java-is-palindrome` 새 버전 | 채택할 만함 | 오답 2개 탈락, 정상 답 유지, 통과로 바뀐 것 0 | 새 버전에서의 최종 통과(16회 실행) |
| 다른 Java 과제로 확대 | 이 기록에는 근거 없음 | 통과 본문 중 후보 0개 | 규칙이 놓친 것, 다른 모델 |
| Python `raise` | 허용 여부 결정 필요 | 막힌 시도의 71%(56/79), 28회 실행 통과 0, Java는 `throw` 허용 | 허용 시 재채점 결과 |
| 그 밖의 막힌 연산 | 영향 작음(이 기록에서) | 합쳐 23개 시도, 5개 과제 | - |
