# select3와 retry2 본 측정

커밋 5b51e21dbcb6a9ad9e1367d55d36529054d8347c. 준비 시작 2026-12-12T22:40:23+09:00, 집계 종료 2026-12-13T06:04:47+09:00 (KST).

Ollama 0.40.22, Docker 판정 이미지 olca-rerun-verifier:local, 과제 coding-tasks-v2, 정책 2판. Gradle CodingRun 시험 실패 0건. Python 단위 시험 37개 통과.

| 모델 | digest |
|---|---|
| qwen2.5:3b | 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b |
| gemma2:2b | 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7 |
| llama3.2:3b | a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72 |

## smoke2 관문

2026-12-12T22:52:14+09:00부터 2026-12-12T22:56:46+09:00까지 8회, 271.6초.

- a. RUN_ERROR 0건. ENV_UNVERIFIABLE는 select3 0건, retry2 0건.
- b. python-sum-evens의 select3 두 번째 요청에서 ANSWER_ABORTED가 기록됐고 세 번째 후보까지 진행됐다.
- c. select3 요청은 201, 202, 203 순서로 실제 시도 수만큼 전송됐다. 피드백 파일은 0개였다.

| 과제 | 흐름 | 상태 | 시도별 outcome | 요청 시드 | 피드백 파일 |
|---|---|---|---|---|---|
| java-is-sorted | select3 | PASS_FIRST_TRY | PASSED | 201 | 0 |
| java-is-sorted | retry2 | PASS_FIRST_TRY | PASSED | 201 | 0 |
| python-rotate-left | select3 | FAIL_AFTER_RETRY | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | 201, 202, 203 | 0 |
| python-rotate-left | retry2 | FAIL_AFTER_RETRY | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | 201, 201, 201 | 2 |
| java-collapse-runs | select3 | FAIL_AFTER_RETRY | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | 201, 202, 203 | 0 |
| java-collapse-runs | retry2 | FAIL_AFTER_RETRY | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | 201, 201, 201 | 2 |
| python-sum-evens | select3 | FAIL_AFTER_RETRY | FORMAT_ERROR → ANSWER_ABORTED → FORMAT_ERROR | 201, 202, 203 | 0 |
| python-sum-evens | retry2 | FAIL_AFTER_RETRY | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR | 201, 201, 201 | 2 |

## 본 측정

| 폴더 | 시작 | 종료 | 초 | 실행 | 재실행 | 재실행 사유 |
|---|---|---|---|---|---|---|
| qwen2.5-3b | 2026-12-12T22:57:20+09:00 | 2026-12-13T00:59:07+09:00 | 7307.5 | 300 | 0 | 없음 |
| gemma2-2b | 2026-12-13T00:59:07+09:00 | 2026-12-13T03:41:49+09:00 | 9761.2 | 300 | 0 | 없음 |
| llama3.2-3b | 2026-12-13T03:41:49+09:00 | 2026-12-13T06:04:47+09:00 | 8577.9 | 300 | 0 | 없음 |

| 폴더 | PASS_FIRST_TRY | PASS_SELECTED | PASS_AFTER_FIX | FAIL_AFTER_RETRY | RULE_VIOLATION | ENV_UNVERIFIABLE | RUN_ERROR |
|---|---|---|---|---|---|---|---|
| qwen2.5-3b | 150 | 44 | 7 | 87 | 12 | 0 | 0 |
| gemma2-2b | 130 | 31 | 3 | 127 | 9 | 0 | 0 |
| llama3.2-3b | 92 | 41 | 20 | 100 | 47 | 0 | 0 |

### 남은 환경 문제와 실행 오류

| 모델 폴더 | ENV_UNVERIFIABLE | RUN_ERROR | 과제·흐름·시드·사유 |
|---|---|---|---|
| qwen2.5-3b | 0 | 0 | 해당 없음 |
| gemma2-2b | 0 | 0 | 해당 없음 |
| llama3.2-3b | 0 | 0 | 해당 없음 |

### select3 규칙 위반의 attempts와 흐름별 ANSWER_ABORTED 실행 수

본 측정 900회 기준.
| 폴더 | 위반 1번 | 위반 2번 | 위반 3번 | 중단 select3 | 중단 retry2 |
|---|---|---|---|---|---|
| qwen2.5-3b | 2 | 4 | 1 | 1 | 0 |
| gemma2-2b | 2 | 2 | 1 | 0 | 0 |
| llama3.2-3b | 15 | 3 | 7 | 0 | 0 |
| 합계 | 19 | 9 | 9 | 1 | 0 |

## select-flow.md 전문

# 후보 선택 흐름 대조

근거 없는 실행 900회. 온도 0.8. 커밋 5b51e21. 폴더는 읽기만 했습니다.

## 흐름별

| 모델 | 흐름 | 실행 | 시드 | 최종 통과 평균 (시드별) | 1차 통과 | 통과한 시도 번호별 수 | 냈지만 비공개 실패 | 생성 중단된 후보 | 실행당 받은 답 평균 | 상태별 수 |
|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| gemma2:2b | select3 | 150 | 3 | 32.0 (33, 30, 33) | 65 | 1번째 65, 2번째 18, 3번째 13 | 7 | 0 | 1.88 | FAIL_AFTER_RETRY 49, PASS_FIRST_TRY 65, PASS_SELECTED 31, RULE_VIOLATION 5 |
| gemma2:2b | retry2 | 150 | 3 | 22.67 (18, 25, 25) | 65 | 1번째 65, 2번째 3 | 6 | 0 | 2.07 | FAIL_AFTER_RETRY 78, PASS_AFTER_FIX 3, PASS_FIRST_TRY 65, RULE_VIOLATION 4 |
| llama3.2:3b | select3 | 150 | 3 | 29.0 (29, 32, 26) | 46 | 1번째 46, 2번째 29, 3번째 12 | 3 | 0 | 1.96 | FAIL_AFTER_RETRY 38, PASS_FIRST_TRY 46, PASS_SELECTED 41, RULE_VIOLATION 25 |
| llama3.2:3b | retry2 | 150 | 3 | 22.0 (27, 19, 20) | 46 | 1번째 46, 2번째 12, 3번째 8 | 0 | 0 | 2.1 | FAIL_AFTER_RETRY 62, PASS_AFTER_FIX 20, PASS_FIRST_TRY 46, RULE_VIOLATION 22 |
| qwen2.5:3b | select3 | 150 | 3 | 39.67 (41, 39, 39) | 75 | 1번째 75, 2번째 26, 3번째 18 | 0 | 1 | 1.77 | FAIL_AFTER_RETRY 24, PASS_FIRST_TRY 75, PASS_SELECTED 44, RULE_VIOLATION 7 |
| qwen2.5:3b | retry2 | 150 | 3 | 27.33 (31, 24, 27) | 75 | 1번째 75, 2번째 6, 3번째 1 | 0 | 0 | 1.93 | FAIL_AFTER_RETRY 63, PASS_AFTER_FIX 7, PASS_FIRST_TRY 75, RULE_VIOLATION 5 |

- "최종 통과 평균"은 시드별 통과 수(과제 수 기준)의 평균입니다.
- "냈지만 비공개 실패"는 마지막 답이 공개 사례를 모두 통과하고 비공개 사례에서 떨어진 실행입니다.
- "생성 중단된 후보"는 모델 서버가 반복 생성을 감지해 끊은 요청 수입니다. 후보 선택 흐름은 그 후보를 버리고 다음을 받고, 기존 흐름은 실행 전체가 ENV_UNVERIFIABLE로 끝나 짝에서 빠집니다.
- "실행당 받은 답 평균"은 판정된 실행의 시도 수 평균입니다. 흐름마다 모델 호출 수가 얼마나 다른지 보여 줍니다.

## 같은 과제·시드끼리

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 통과 | A만 통과 (문제 수) | B만 통과 (문제 수) | 시드별 통과 A : B |
|---|---|---|---:|---:|---|---|---|
| gemma2:2b | select3 | retry2 | 150 | 68 | 28 (19) | 0 (0) | 201 → 33 : 18, 211 → 30 : 25, 221 → 33 : 25 |
| llama3.2:3b | select3 | retry2 | 150 | 53 | 34 (18) | 13 (9) | 201 → 29 : 27, 211 → 32 : 19, 221 → 26 : 20 |
| qwen2.5:3b | select3 | retry2 | 150 | 79 | 40 (20) | 3 (3) | 201 → 41 : 31, 211 → 39 : 24, 221 → 39 : 27 |

- Java와 Python 과제는 같은 문제를 공유합니다. 괄호 안은 문제 수(25개 기준)이고, 과제 수를 독립 표본으로 읽지 않습니다.
- 같은 시드라도 두 흐름의 1차 답은 같은 요청입니다(온도와 시드가 같음). 갈리는 것은 2번째 이후입니다.

# qwen2.5-3b

## 자체 검증 있음과 없음 비교

같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 "비교 대상" 조건과 짝지었습니다. 자체 검증은 제출 전에 답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.
"재시도 N회"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 자체 검증을 이 조건과 짝지은 줄이 "더 많이 고쳐서"가 아닌 차이를 보여 줍니다.
"+방향"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, "+원인"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.

"짝"은 양쪽 모두 집계 대상인 수입니다. 한쪽만 기록된 조건과, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝은 뒤의 세 열에 따로 적습니다.

| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 | 조건만 기록 | 비교 대상만 기록 | 제외된 짝 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b · 후보 3개 | qwen2.5:3b · 재시도 2회 | 근거 없음 | 150 | 1차 통과 | 75 | 0 | 0 | 75 | 0 | 0 | 0 |
| qwen2.5:3b · 후보 3개 | qwen2.5:3b · 재시도 2회 | 근거 없음 | 150 | 최종 통과 | 79 | 40 | 3 | 28 | 0 | 0 | 0 |

- qwen2.5:3b · 후보 3개 (비교 대상 qwen2.5:3b · 재시도 2회) · 근거 없음: 이 조건에서만 최종 통과한 과제 40개: java-chunk-sums, java-chunk-sums, java-collapse-runs, java-count-greater, java-dedupe-first-occurrence, java-evens-first, java-evens-first, java-is-palindrome, java-longest-run, java-majority-value, java-majority-value, java-most-frequent, java-most-frequent, java-remove-value, java-second-largest, java-smallest-missing-positive, java-smallest-missing-positive, java-swap-pairs, java-two-sum-indices, java-two-sum-indices, python-collapse-runs, python-count-greater, python-count-greater, python-evens-first, python-has-pair-sum, python-has-pair-sum, python-insert-position, python-longest-run, python-longest-run, python-majority-value, python-majority-value, python-max-adjacent-diff, python-max-adjacent-diff, python-prefix-max, python-running-sum, python-second-largest, python-swap-pairs, python-swap-pairs, python-swap-pairs, python-unique-only
- qwen2.5:3b · 후보 3개 (비교 대상 qwen2.5:3b · 재시도 2회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 3개: java-second-largest, python-evens-first, python-most-frequent

# gemma2-2b

## 자체 검증 있음과 없음 비교

같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 "비교 대상" 조건과 짝지었습니다. 자체 검증은 제출 전에 답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.
"재시도 N회"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 자체 검증을 이 조건과 짝지은 줄이 "더 많이 고쳐서"가 아닌 차이를 보여 줍니다.
"+방향"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, "+원인"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.

"짝"은 양쪽 모두 집계 대상인 수입니다. 한쪽만 기록된 조건과, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝은 뒤의 세 열에 따로 적습니다.

| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 | 조건만 기록 | 비교 대상만 기록 | 제외된 짝 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b · 후보 3개 | gemma2:2b · 재시도 2회 | 근거 없음 | 150 | 1차 통과 | 65 | 0 | 0 | 85 | 0 | 0 | 0 |
| gemma2:2b · 후보 3개 | gemma2:2b · 재시도 2회 | 근거 없음 | 150 | 최종 통과 | 68 | 28 | 0 | 54 | 0 | 0 | 0 |

- gemma2:2b · 후보 3개 (비교 대상 gemma2:2b · 재시도 2회) · 근거 없음: 이 조건에서만 최종 통과한 과제 28개: java-chunk-sums, java-collapse-runs, java-dedupe-first-occurrence, java-has-pair-sum, java-has-pair-sum, java-is-sorted, java-local-peaks, java-longest-run, java-max-adjacent-diff, java-max-adjacent-diff, java-rotate-left, java-smallest-missing-positive, java-two-sum-indices, java-unique-only, python-collapse-runs, python-count-distinct, python-evens-first, python-evens-first, python-insert-position, python-insert-position, python-longest-run, python-prefix-max, python-prefix-max, python-remove-value, python-remove-value, python-running-sum, python-running-sum, python-second-largest
- gemma2:2b · 후보 3개 (비교 대상 gemma2:2b · 재시도 2회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

# llama3.2-3b

## 자체 검증 있음과 없음 비교

같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 "비교 대상" 조건과 짝지었습니다. 자체 검증은 제출 전에 답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.
"재시도 N회"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 자체 검증을 이 조건과 짝지은 줄이 "더 많이 고쳐서"가 아닌 차이를 보여 줍니다.
"+방향"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, "+원인"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.

"짝"은 양쪽 모두 집계 대상인 수입니다. 한쪽만 기록된 조건과, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝은 뒤의 세 열에 따로 적습니다.

| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 | 조건만 기록 | 비교 대상만 기록 | 제외된 짝 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · 후보 3개 | llama3.2:3b · 재시도 2회 | 근거 없음 | 150 | 1차 통과 | 46 | 0 | 0 | 104 | 0 | 0 | 0 |
| llama3.2:3b · 후보 3개 | llama3.2:3b · 재시도 2회 | 근거 없음 | 150 | 최종 통과 | 53 | 34 | 13 | 50 | 0 | 0 | 0 |

- llama3.2:3b · 후보 3개 (비교 대상 llama3.2:3b · 재시도 2회) · 근거 없음: 이 조건에서만 최종 통과한 과제 34개: java-collapse-runs, java-count-distinct, java-dedupe-first-occurrence, java-evens-first, java-evens-first, java-insert-position, java-is-sorted, java-local-peaks, java-max-adjacent-diff, java-rotate-left, java-rotate-left, java-running-sum, java-second-largest, java-second-largest, java-smallest-missing-positive, java-sum-evens, java-sum-evens, java-swap-pairs, java-swap-pairs, java-two-sum-indices, java-two-sum-indices, python-count-distinct, python-count-distinct, python-evens-first, python-has-pair-sum, python-has-pair-sum, python-has-pair-sum, python-insert-position, python-insert-position, python-is-palindrome, python-local-peaks, python-local-peaks, python-remove-value, python-rotate-left
- llama3.2:3b · 후보 3개 (비교 대상 llama3.2:3b · 재시도 2회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 13개: java-collapse-runs, java-count-greater, java-is-palindrome, java-prefix-max, java-sum-evens, python-collapse-runs, python-is-sorted, python-is-sorted, python-majority-value, python-prefix-max, python-rotate-left, python-sum-evens, python-unique-only

## 실행 명령 (KST)

~~~~text
2026-12-12T22:40:23+09:00 git -c safe.directory=D:/Code/OLCA branch --show-current
2026-12-12T22:40:23+09:00 git -c safe.directory=D:/Code/OLCA status --porcelain --untracked-files=no
2026-12-12T22:40:23+09:00 git -c safe.directory=D:/Code/OLCA fetch origin claude/pensive-mendel-wqjv1v
2026-12-12T22:40:25+09:00 git -c safe.directory=D:/Code/OLCA rev-parse 5b51e21^{commit}
2026-12-12T22:40:25+09:00 git -c safe.directory=D:/Code/OLCA merge --ff-only 5b51e21dbcb6a9ad9e1367d55d36529054d8347c
2026-12-12T22:40:26+09:00 git -c safe.directory=D:/Code/OLCA rev-parse HEAD
2026-12-12T22:40:26+09:00 git -c safe.directory=D:/Code/OLCA bundle create C:\Users\grim6\AppData\Local\Temp\olca-select-cabb253903d9479e9b3cba85ee42a75a.bundle refs/heads/claude/pensive-mendel-wqjv1v
2026-12-12T22:40:26+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca C:\Users\grim6\AppData\Local\Temp\olca-select-cabb253903d9479e9b3cba85ee42a75a.bundle mycom@192.168.0.109:/tmp/olca-select-cabb253903d9479e9b3cba85ee42a75a.bundle
2026-12-12T22:40:27+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git status --porcelain --untracked-files=no"
2026-12-12T22:40:27+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git fetch /tmp/olca-select-cabb253903d9479e9b3cba85ee42a75a.bundle refs/heads/claude/pensive-mendel-wqjv1v"
2026-12-12T22:40:27+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git merge --ff-only FETCH_HEAD"
2026-12-12T22:40:28+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && git rev-parse HEAD"
2026-12-12T22:40:28+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && test ! -e experiments/select-flow/smoke2"
2026-12-12T22:40:28+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && test ! -e experiments/select-flow/qwen2.5-3b"
2026-12-12T22:40:29+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && test ! -e experiments/select-flow/gemma2-2b"
2026-12-12T22:40:29+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && test ! -e experiments/select-flow/llama3.2-3b"
2026-12-12T22:40:29+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && test ! -e experiments/select-flow/report"
2026-12-12T22:40:30+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && ./gradlew --offline -q test --tests '*CodingRun*'"
2026-12-12T22:52:06+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 -m unittest discover -s scripts/experiments -p 'test_*.py'"
2026-12-12T22:52:09+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && ./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p'"
2026-12-12T22:52:13+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && curl -fsS http://192.168.0.6:11434/api/version"
2026-12-12T22:52:14+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && curl -fsS http://192.168.0.6:11434/api/tags"
CP=/home/mycom/work/olca-rerun-h3WWDymx/code/build/classes/java/main:/home/mycom/work/olca-rerun-h3WWDymx/code/build/resources/main:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-devtools/4.0.6/2f45ebafbfc961cf55d4aa4a49bc1637bd6d0d2/spring-boot-devtools-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-data-jpa/4.0.6/7ae183d29edb5b8583685ea71021105eafc99ad9/spring-boot-starter-data-jpa-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.querydsl/querydsl-jpa/5.1.0/f44ee79a324cf92d6821eca736b2028e69542050/querydsl-jpa-5.1.0-jakarta.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-data-mongodb-reactive/4.0.6/7696abd585b890c7111c3ed6ad6ce90a75aca8ac/spring-boot-starter-data-mongodb-reactive-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-validation/4.0.6/1073fb7a768fe557bd5cc7bd26a2ed3ef08cc701/spring-boot-starter-validation-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-webflux/4.0.6/df4370b1c7ded21522f3f4c0f4196e0cc5a7ac84/spring-boot-starter-webflux-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-websocket/4.0.6/112faa3d8e866277472263d739c267214d316a4c/spring-boot-starter-websocket-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-jdbc/4.0.6/134232052dcbf089ff52e37aea3ae81c9448c746/spring-boot-starter-jdbc-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-webmvc/4.0.6/a7ac55e4eb7cf4d2931557135f90870003641290/spring-boot-starter-webmvc-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-starter-model-ollama/2.0.0-M6/22ab887bb85b4e6ae60bee5e7884721c4135befa/spring-ai-starter-model-ollama-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-webclient/4.0.6/6751df340b29caa1ab3be16e0797ac4320b0e2e1/spring-boot-starter-webclient-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-restclient/4.0.6/4854e8cc0eb01b1c43b2863fddcb4a837feb89c2/spring-boot-starter-restclient-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-jackson/4.0.6/38895733cded8ac4007d7ee028e3bf1f718514f1/spring-boot-starter-jackson-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-reactor-netty/4.0.6/dbe5c0c7a8156c92eb81a8b60526671dfa0b4ca9/spring-boot-starter-reactor-netty-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-tomcat/4.0.6/b646e4b063dacdf5079efcfa685c4a8803ff4ac1/spring-boot-starter-tomcat-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-autoconfigure-model-chat-client/2.0.0-M6/a96cf0d70d7a9fbc5068b0bcdbef0da6796a4186/spring-ai-autoconfigure-model-chat-client-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-autoconfigure-model-chat-memory/2.0.0-M6/c9abf49ca2b9164864674b27018a245e8c59b265/spring-ai-autoconfigure-model-chat-memory-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-autoconfigure-model-ollama/2.0.0-M6/f6926c9793fcd134b9498492ab2209d9fc2ed699/spring-ai-autoconfigure-model-ollama-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-autoconfigure-retry/2.0.0-M6/abfec75bc6db7fbe0784424e0c76c9a050976740/spring-ai-autoconfigure-retry-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-autoconfigure-model-tool/2.0.0-M6/b1d262a05c1f342c647669193f6325b7209c2726/spring-ai-autoconfigure-model-tool-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-autoconfigure-model-chat-observation/2.0.0-M6/b6966f010e5d7e042639b685dd9cb8dd31cc4a9/spring-ai-autoconfigure-model-chat-observation-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-autoconfigure-model-embedding-observation/2.0.0-M6/87243ddcddbcd6c3dbe7d87a83cf7fbab2c6c37/spring-ai-autoconfigure-model-embedding-observation-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter/4.0.6/589f058443a5ca53cf38253fa05aa69dd0e87e0e/spring-boot-starter-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-autoconfigure/4.0.6/95db07bd446a6bc10e791a1502a0c542a81872d1/spring-boot-autoconfigure-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-data-jpa/4.0.6/e4f73ed89d180378acdad704b1b88d8cfd191862/spring-boot-data-jpa-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-hibernate/4.0.6/1583369af62ba1e587e6f82c8c95dff5694e63b/spring-boot-hibernate-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-jpa/4.0.6/2298c83f9e4473998fe1c695d42f3fcc161f6eb3/spring-boot-jpa-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-jdbc/4.0.6/fd649f51a6cef57b011167676f67ccfd51901932/spring-boot-jdbc-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-reactor/4.0.6/506c4920d9e7db6d6e7fd8bdcc92a533cad57a31/spring-boot-reactor-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-validation/4.0.6/51358336fd67ff8db81cf53d1f3cdc86206889bb/spring-boot-validation-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-webflux/4.0.6/f05041dc9e89d92b6e7974914d4e439a675a3066/spring-boot-webflux-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-websocket/4.0.6/61b53c63d89880e8f5f5579bc47980a5cfba027b/spring-boot-websocket-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-data-mongodb/4.0.6/a1dbc8137515269bd6bc43e21c0495a7a181e0c1/spring-boot-data-mongodb-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-data-commons/4.0.6/4702c0e63d5164330fbaef7a5e55d0d173cc3ab9/spring-boot-data-commons-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-sql/4.0.6/2526bc5a53f0ca3c029a4c02a1360a25c9e226d4/spring-boot-sql-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-transaction/4.0.6/c7ebf15df555b5e8895e936609b1afa0ba2c1264/spring-boot-transaction-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-mongodb/4.0.6/a4955d74e77cfb11dc4a9c2db0e54a36bf6b7cf3/spring-boot-mongodb-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-jackson/4.0.6/506bcf91451a44789dd5d9ef1855d524069140ef/spring-boot-jackson-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-reactor-netty/4.0.6/33a44436fe45d3bb6f1e08d7534b67b46155f0ce/spring-boot-reactor-netty-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-tomcat-runtime/4.0.6/93cb616795ce25f7fd58ef3d1dcc8c3ed2d82578/spring-boot-starter-tomcat-runtime-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-tomcat/4.0.6/46bcbbdd2bddd2a6932bbdcf9ac2d943a83f0629/spring-boot-tomcat-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-web-server/4.0.6/8a087bc97418b3082fe402b3241260180fa7133e/spring-boot-web-server-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-webclient/4.0.6/1225bcdd10c5653ad460617ce5fa798b6e9d9821/spring-boot-webclient-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-http-codec/4.0.6/dafce2efbd97d114798d8ce9430f2de3e1954f52/spring-boot-http-codec-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-webmvc/4.0.6/2a5877540d8f8bd4df5071d1848fc0a30384117b/spring-boot-webmvc-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-restclient/4.0.6/60f5ed7b21a2316e14df78e707bb068bab0b32f2/spring-boot-restclient-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-http-client/4.0.6/6cc23c0cf5811c99f9ceccf6efe75ed7646a7e8b/spring-boot-http-client-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-http-converter/4.0.6/2e880be042b7543e6767d99a8f5777d41e92be93/spring-boot-http-converter-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-persistence/4.0.6/43caab2de2aeaf4a7ae9aa5c5e049722697c06a2/spring-boot-persistence-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-netty/4.0.6/3b4262348951f383dbe48b57628b6ea12fa4d0d7/spring-boot-netty-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-servlet/4.0.6/8a1d703662d560a7826c61a908f5307e795cb370/spring-boot-servlet-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot/4.0.6/5bcc4d77a2ff7d18274f2394b5eea1d658e46305/spring-boot-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.data/spring-data-jpa/4.0.5/fbb375863a4deb4df21b803756b97b767e18559a/spring-data-jpa-4.0.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.data/spring-data-mongodb/5.0.5/bf1a132b1fedf2d3afadea2a513269167bb4391c/spring-data-mongodb-5.0.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-websocket/7.0.7/b22df7ec1d134cf00ba42fca957e92df8a390c93/spring-websocket-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-webmvc/7.0.7/5d7758ed288cda1eacae4b96defb9eed3a7e561d/spring-webmvc-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-client-chat/2.0.0-M6/cd79b99650ca748584d86902b111e68b44928eb8/spring-ai-client-chat-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-ollama/2.0.0-M6/45552f3f510d745117fa476a0518cca4e67e1076/spring-ai-ollama-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-model/2.0.0-M6/fd5d9409eb877999a0436c72bbaf4aca2b536cf5/spring-ai-model-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-template-st/2.0.0-M6/665089072a16c85eeacf95c6a83ff906ca822db5/spring-ai-template-st-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-commons/2.0.0-M6/264d321f6631a9fd25f10be1be05e61ed47c0c9e/spring-ai-commons-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-context/7.0.7/bd71294ceaa815abcdbbf5e116c9382103845139/spring-context-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-aop/7.0.7/21045648cc638653fb872da3b3fdd50b1cb7b370/spring-aop-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-aspects/7.0.7/e507bc50ddca9ee54c37191f9c96e5f491459d3c/spring-aspects-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.aspectj/aspectjweaver/1.9.25.1/a713c790da4d794c7dfb542b550d4e44898d5e23/aspectjweaver-1.9.25.1.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.java-websocket/Java-WebSocket/1.5.3/9c26b6a6e732a1242db576a50dc3a12e446e2717/Java-WebSocket-1.5.3.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.mysql/mysql-connector-j/9.7.0/4e6e3e8765e4a9d0609744b3e8fe75afe1b98cba/mysql-connector-j-9.7.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.h2database/h2/2.4.240/686180ad33981ad943fdc0ab381e619b2c2fdfe5/h2-2.4.240.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.querydsl/querydsl-core/5.1.0/be322c3fe98de8e7c204afb8860bfabd81a3bafd/querydsl-core-5.1.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.mongodb/mongodb-driver-reactivestreams/5.6.5/e89f2af280b0336febf8f350b076c29e4d70bed/mongodb-driver-reactivestreams-5.6.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-orm/7.0.7/c5f883ce3bf4407a8c86751e3fa3a2fac4482626/spring-orm-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-jdbc/7.0.7/7369c7cc321b649f291c6222e5982d75878845c5/spring-jdbc-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-webflux/7.0.7/82c4539a4db9b3a6b50b181453b4107d86e4282e/spring-webflux-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-messaging/7.0.7/5c053835a5c1e561fc3af7a680dbb0ad006be225/spring-messaging-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.data/spring-data-commons/4.0.5/eed2c7272ba1b13456124949a2bdcbd035ab1154/spring-data-commons-4.0.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-tx/7.0.7/c398a2ab7706e16c90be33ff9eaafcb2872d73bf/spring-tx-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.ai/spring-ai-retry/2.0.0-M6/cffcf996365760cb666a9170675ecfcb7ad4bee6/spring-ai-retry-2.0.0-M6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-web/7.0.7/8c6ba7dd1ef6a3d9246b08885185806426daa7ec/spring-web-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-beans/7.0.7/1278f23233223c480880b62234c96fb3545ba104/spring-beans-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-expression/7.0.7/90c3dc3174244786c33eb3a2be8c5006cfc7389b/spring-expression-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework/spring-core/7.0.7/4f85340fd463031cd93a0629a0323bb467ae51aa/spring-core-7.0.7.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.zaxxer/HikariCP/7.0.2/c2b43c946b86a14a96342379e22b004c56c6166d/HikariCP-7.0.2.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.springframework.boot/spring-boot-starter-logging/4.0.6/eb85ce7bf1c9bdc660a267d9cb481470609bac30/spring-boot-starter-logging-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/ch.qos.logback/logback-classic/1.5.32/2b1042c50f508f2eb402bd4d22ccbdf94cc37d2e/logback-classic-1.5.32.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.apache.logging.log4j/log4j-to-slf4j/2.25.4/68df56640a5d245192e91bd2ac89e504b477cc10/log4j-to-slf4j-2.25.4.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.slf4j/jul-to-slf4j/2.0.17/524cb6ccc2b68a57604750e1ab8b13b5a786a6aa/jul-to-slf4j-2.0.17.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.github.victools/jsonschema-generator/5.0.0/c3db83983c3bf81a2ea7da29c9cb35dfe3c87594/jsonschema-generator-5.0.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.github.victools/jsonschema-module-jackson/5.0.0/e378b5df91e566552e36a96990728a45e780b8ee/jsonschema-module-jackson-5.0.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.github.victools/jsonschema-module-swagger-2/5.0.0/abddfdd7ec7337b483ace47449e7d638582c3242/jsonschema-module-swagger-2-5.0.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.networknt/json-schema-validator/3.0.1/c376290e5c7a3f95d36d8ad1679e18bfb42ed90d/json-schema-validator-3.0.1.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.slf4j/slf4j-api/2.0.17/d9e58ac9c7779ba3bf8142aff6c830617a7fe60f/slf4j-api-2.0.17.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/jakarta.annotation/jakarta.annotation-api/3.0.0/54f928fadec906a99d558536756d171917b9d936/jakarta.annotation-api-3.0.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.yaml/snakeyaml/2.5/2d53ddec134280cb384c1e35d094e5f71c1f2316/snakeyaml-2.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.mysema.commons/mysema-commons-lang/0.2.4/d09c8489d54251a6c22fbce804bdd4a070557317/mysema-commons-lang-0.2.4.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.projectreactor.netty/reactor-netty-http/1.3.5/dd693f3211b1c92619fabaf88bb4c5dd13a2d57/reactor-netty-http-1.3.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.projectreactor.netty/reactor-netty-core/1.3.5/9cfa82dfe196206b61e55a053c82ad02af8a1d07/reactor-netty-core-1.3.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.projectreactor/reactor-core/3.8.5/e3afac59d35d67364b64389e2ed7cd274829df71/reactor-core-3.8.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.mongodb/mongodb-driver-core/5.6.5/e3136ccb4711f6ab6c32cedd929ee212df1e11d5/mongodb-driver-core-5.6.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.mongodb/bson-record-codec/5.6.5/abb2ef0f9a258ae7a33c13dc1fb7849d315351e9/bson-record-codec-5.6.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.mongodb/bson/5.6.5/1d16ccf63ff7e131f3fa2e47947c08dc8326b435/bson-5.6.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.reactivestreams/reactive-streams/1.0.4/3864a1320d97d7b045f729a326e1e077661f31b7/reactive-streams-1.0.4.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.apache.tomcat.embed/tomcat-embed-el/11.0.21/ab5200daf4fac467fa0e73598cdc10de6ce1c139/tomcat-embed-el-11.0.21.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.hibernate.validator/hibernate-validator/9.0.1.Final/28c0e41ecc84d1f0b8b6d81d16e0784e63364e68/hibernate-validator-9.0.1.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/commons-logging/commons-logging/1.3.6/63e78ca6cd446c0ad166d14f03ed99e7efb3896d/commons-logging-1.3.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.micrometer/micrometer-core/1.16.5/eed1add84bba09a75ac35733cb0ed6bf5a1d3cb7/micrometer-core-1.16.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.micrometer/micrometer-observation/1.16.5/9dff48a7a9dd84d9083e30a36855bb21a7d6836e/micrometer-observation-1.16.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.micrometer/micrometer-commons/1.16.5/f8c25a4e35d5049d41d8446b111b9891ae407881/micrometer-commons-1.16.5.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.micrometer/context-propagation/1.2.1/8951419f78e7bc7e0db246cd9d987d254b014e29/context-propagation-1.2.1.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.jspecify/jspecify/1.0.0/7425a601c1c7ec76645a78d22b8c6a627edee507/jspecify-1.0.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.hibernate.orm/hibernate-core/7.2.12.Final/9e10d41a4cd7fbb045cb978676dffe23a0adf1e0/hibernate-core-7.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.antlr/antlr4-runtime/4.13.2/fc3db6d844df652a3d5db31c87fa12757f13691d/antlr4-runtime-4.13.2.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/jakarta.validation/jakarta.validation-api/3.1.1/ec8622148afc5564235d17af80ea80288d0e7f92/jakarta.validation-api-3.1.1.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.hibernate.models/hibernate-models/1.0.1/3158c5f9309494b905de62c72f6f02d108aea651/hibernate-models-1.0.1.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.jboss.logging/jboss-logging/3.6.3.Final/1cc9f976725720bb4a66f80af3e3aa6b9890d969/jboss-logging-3.6.3.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.fasterxml/classmate/1.7.3/f61c7e7b81e9249b0f6a05914eff9d54fb09f4a0/classmate-1.7.3.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/tools.jackson.dataformat/jackson-dataformat-yaml/3.1.2/3d782286464620deeed1f1733a960e7fd4c179df/jackson-dataformat-yaml-3.1.2.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/tools.jackson.core/jackson-core/3.1.2/d0da2e67ffb0b7cf5aba0436b315aa3eb3eb37ca/jackson-core-3.1.2.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/tools.jackson.core/jackson-databind/3.1.2/2550e04829fc14566ddab7b9564ba886a9c6a532/jackson-databind-3.1.2.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/ch.qos.logback/logback-core/1.5.32/fdfb3ff9a842303d4a95207294a6c6bc64e2605d/logback-core-1.5.32.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.apache.logging.log4j/log4j-api/2.25.4/89ff2217b193fb187b134aa6ebcbfa8a28b018a9/log4j-api-2.25.4.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/jakarta.persistence/jakarta.persistence-api/3.2.0/bb75a113f3fa191c2c7ee7b206d8e674251b3129/jakarta.persistence-api-3.2.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/jakarta.transaction/jakarta.transaction-api/2.0.1/51a520e3fae406abb84e2e1148e6746ce3f80a1a/jakarta.transaction-api-2.0.1.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/net.bytebuddy/byte-buddy/1.17.8/af5735f63d00ca47a9375fae5c7471a36331c6ed/byte-buddy-1.17.8.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.glassfish.jaxb/jaxb-runtime/4.0.6/fb95ebb62564657b2fedfe165b859789ef3a8711/jaxb-runtime-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.glassfish.jaxb/jaxb-core/4.0.6/8e61282303777fc98a00cc3affd0560d68748a75/jaxb-core-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/jakarta.xml.bind/jakarta.xml.bind-api/4.0.4/d6d2327f3817d9a33a3b6b8f2e15a96bc2e7afdc/jakarta.xml.bind-api-4.0.4.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/jakarta.inject/jakarta.inject-api/2.0.1/4c28afe1991a941d7702fe1362c365f0a8641d1e/jakarta.inject-api-2.0.1.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.fasterxml.jackson.core/jackson-annotations/2.21/b1bc1868bf02dc0bd6c7836257a036a331005309/jackson-annotations-2.21.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-http2/4.2.12.Final/383b786cfc2549978390a2881ff3c146cc22bb54/netty-codec-http2-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-http3/4.2.12.Final/4c1d110b95a00688f288bc93d11acb6dba3466ca/netty-codec-http3-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-handler-proxy/4.2.12.Final/2304d930dcd2c2ba3537318395361944938e3d42/netty-handler-proxy-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-http/4.2.12.Final/8dbaa045acc60abf333d428dca4339ce36423bd0/netty-codec-http-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-resolver-dns-native-macos/4.2.12.Final/bd83e728616629cb62b1dd6ee2366498139dea23/netty-resolver-dns-native-macos-4.2.12.Final-osx-x86_64.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-resolver-dns-classes-macos/4.2.12.Final/58388fa99f61a3e6874387e10107a809de16f561/netty-resolver-dns-classes-macos-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-resolver-dns/4.2.12.Final/c7eeea93db8a94947732e318423e5c0d8746e6a9/netty-resolver-dns-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-transport-native-epoll/4.2.12.Final/d5e896a5de7e630a79cb3e02fc4de8a6e69ad4cd/netty-transport-native-epoll-4.2.12.Final-linux-x86_64.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-compression/4.2.12.Final/aa0849118167bc727a8dbdaeccc45d56c1f1e8fb/netty-codec-compression-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-native-quic/4.2.12.Final/632cc4feab6a0583e5a879e05c59acb4bef5d8b0/netty-codec-native-quic-4.2.12.Final-linux-x86_64.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-native-quic/4.2.12.Final/37988fd1ec666656915fd418aded37a01bc65941/netty-codec-native-quic-4.2.12.Final-linux-aarch_64.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-native-quic/4.2.12.Final/54a84890c0a4ef4b44e5c3919b09f67e229d6233/netty-codec-native-quic-4.2.12.Final-osx-x86_64.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-native-quic/4.2.12.Final/ca327d4c0132005fc0bcbe33c110c500083c0740/netty-codec-native-quic-4.2.12.Final-osx-aarch_64.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-native-quic/4.2.12.Final/e794e36f597a26879225ed839c2ee4687a1f21b7/netty-codec-native-quic-4.2.12.Final-windows-x86_64.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-classes-quic/4.2.12.Final/7b393e85c2017ad4f63ac5cc8700babd28934061/netty-codec-classes-quic-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-handler/4.2.12.Final/1ccb2b1eed54ce049b3ff39fde225014526ab6a0/netty-handler-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-dns/4.2.12.Final/d65d2be0cd872c5bb08378b4090232ea3d50793c/netty-codec-dns-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-socks/4.2.12.Final/e7114ff84cea11086b33367468f5cae16aa727a8/netty-codec-socks-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-codec-base/4.2.12.Final/381b47a0cdd126010a7df1c25d25d7bf55c4fddb/netty-codec-base-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-transport-classes-epoll/4.2.12.Final/208f99e5eb334344c51eb921563cd04a3458df66/netty-transport-classes-epoll-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-transport-native-unix-common/4.2.12.Final/8f8e5e39fcf6bebc8ec4c1d855f4f1335756c50e/netty-transport-native-unix-common-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-transport/4.2.12.Final/e9d42074c3d96cf31ce57cc58f6de6f31959b7a8/netty-transport-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-buffer/4.2.12.Final/a1b3a6a4ebaf546860eb119d4e462cd300976ae3/netty-buffer-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-resolver/4.2.12.Final/c59aa586a12e62d80207a00f9cf18eedf69d1012/netty-resolver-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.netty/netty-common/4.2.12.Final/d35ffb9bf5cc0e05ae7408cf6a682b62dceceafc/netty-common-4.2.12.Final.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.apache.tomcat.embed/tomcat-embed-websocket/11.0.21/abed2f9a4a8d7e8b8dfe492b1c6e58ea73825db/tomcat-embed-websocket-11.0.21.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.apache.tomcat.embed/tomcat-embed-core/11.0.21/6d53989fe9f9416eb1295a9c53c7b6fb8e3c04bb/tomcat-embed-core-11.0.21.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/io.swagger.core.v3/swagger-annotations-jakarta/2.2.38/7628340f67c58a7ba9eb965a5b3f8f1d06f9df30/swagger-annotations-jakarta-2.2.38.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.knuddels/jtokkit/1.1.0/b7370f801db3eb8c7c6a2c2c06231909ac6de0b0/jtokkit-1.1.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.eclipse.angus/angus-activation/2.0.3/7f80607ea5014fef0b1779e6c33d63a88a45a563/angus-activation-2.0.3.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/jakarta.activation/jakarta.activation-api/2.1.4/9e5c2a0d75dde71a0bedc4dbdbe47b78a5dc50f8/jakarta.activation-api-2.1.4.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.antlr/ST4/4.3.4/bf68d049dd4e6e104055a79ac3bf9e6307d29258/ST4-4.3.4.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.ethlo.time/itu/1.14.0/c0f9f9d4f4404787e992ab3af5ae95f2fad79e47/itu-1.14.0.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.glassfish.jaxb/txw2/4.0.6/4f4cd53b5ff9a2c5aa1211f15ed2569c57dfb044/txw2-4.0.6.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/com.sun.istack/istack-commons-runtime/4.1.2/18ec117c85f3ba0ac65409136afa8e42bc74e739/istack-commons-runtime-4.1.2.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.hdrhistogram/HdrHistogram/2.2.2/7959933ebcc0f05b2eaa5af0a0c8689fa257b15c/HdrHistogram-2.2.2.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.latencyutils/LatencyUtils/2.0.3/769c0b82cb2421c8256300e907298a9410a2a3d3/LatencyUtils-2.0.3.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.antlr/antlr-runtime/3.5.3/9011fb189c5ed6d99e5f3322514848d1ec1e1416/antlr-runtime-3.5.3.jar:/home/mycom/.gradle/caches/modules-2/files-2.1/org.snakeyaml/snakeyaml-engine/3.0.1/aaa97268dd9fcf97a3e44c96e6a50961d65199dd/snakeyaml-engine-3.0.1.jar
2026-12-12T22:52:14+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 scripts/experiments/run-matrix.py --models qwen2.5:3b --evidence off --self-check select3,retry2 --fresh-model --temperature 0.8 --seeds 201 --tasks java-is-sorted,python-rotate-left,java-collapse-runs,python-sum-evens --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath $CP --out experiments/select-flow/smoke2"
2026-12-12T22:56:57+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && /usr/bin/python3.12 -c 'import json
from pathlib import Path
d=Path('\"'\"'experiments/select-flow/smoke2'\"'\"')
out=[]
for l in (d/'\"'\"'runs.jsonl'\"'\"').read_text().splitlines():
 r=json.loads(l);f=d/'\"'\"'coding-runs'\"'\"'/r['\"'\"'runId'\"'\"']
 req=json.loads((f/'\"'\"'model-requests.json'\"'\"').read_text())['\"'\"'requests'\"'\"']
 out.append([r['\"'\"'taskId'\"'\"'],r['\"'\"'selfCheck'\"'\"'],r['\"'\"'status'\"'\"'],r.get('\"'\"'outcomes'\"'\"'),[x['\"'\"'options'\"'\"']['\"'\"'seed'\"'\"'] for x in req],len(list(f.rglob('\"'\"'feedback-*.txt'\"'\"'))),r['\"'\"'attempts'\"'\"'],(r.get('\"'\"'detail'\"'\"') or '\"'\"''\"'\"').split('\"'\"'\n'\"'\"')[0][:160] if r['\"'\"'status'\"'\"']=='\"'\"'ENV_UNVERIFIABLE'\"'\"' else '\"'\"''\"'\"'])
print(json.dumps(out))'"
2026-12-12T22:57:20+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 scripts/experiments/run-matrix.py --models qwen2.5:3b --evidence off --self-check select3,retry2 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath $CP --out experiments/select-flow/qwen2.5-3b"
2026-12-13T00:59:07+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && /usr/bin/python3.12 -c 'import json,sys
from pathlib import Path
from collections import Counter
d=Path(sys.argv[1]);rows={}
for l in (d/'\"'\"'runs.jsonl'\"'\"').read_text().splitlines():
 r=json.loads(l);rows[(r['\"'\"'taskId'\"'\"'],r['\"'\"'selfCheck'\"'\"'],r['\"'\"'seed'\"'\"'])]=r
errors=[];aborted=Counter();viol=Counter();status=Counter()
for (task,flow,seed),r in rows.items():
 status[r['\"'\"'status'\"'\"']]+=1
 if flow=='\"'\"'select3'\"'\"' and r['\"'\"'status'\"'\"']=='\"'\"'RULE_VIOLATION'\"'\"':viol[r['\"'\"'attempts'\"'\"']]+=1
 if '\"'\"'ANSWER_ABORTED'\"'\"' in (r.get('\"'\"'outcomes'\"'\"') or []):aborted[flow]+=1
 if r['\"'\"'status'\"'\"'] in ('\"'\"'ENV_UNVERIFIABLE'\"'\"','\"'\"'RUN_ERROR'\"'\"'):
  detail=(r.get('\"'\"'detail'\"'\"') or '\"'\"''\"'\"').split('\"'\"'\n'\"'\"')[0]
  errors.append([task,flow,seed,r['\"'\"'status'\"'\"'],detail])
print(json.dumps(dict(n=len(rows),errors=errors,aborted=aborted,viol=viol,status=status)))' experiments/select-flow/qwen2.5-3b"
2026-12-13T00:59:07+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 scripts/experiments/run-matrix.py --models gemma2:2b --evidence off --self-check select3,retry2 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath $CP --out experiments/select-flow/gemma2-2b"
2026-12-13T03:41:48+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && /usr/bin/python3.12 -c 'import json,sys
from pathlib import Path
from collections import Counter
d=Path(sys.argv[1]);rows={}
for l in (d/'\"'\"'runs.jsonl'\"'\"').read_text().splitlines():
 r=json.loads(l);rows[(r['\"'\"'taskId'\"'\"'],r['\"'\"'selfCheck'\"'\"'],r['\"'\"'seed'\"'\"'])]=r
errors=[];aborted=Counter();viol=Counter();status=Counter()
for (task,flow,seed),r in rows.items():
 status[r['\"'\"'status'\"'\"']]+=1
 if flow=='\"'\"'select3'\"'\"' and r['\"'\"'status'\"'\"']=='\"'\"'RULE_VIOLATION'\"'\"':viol[r['\"'\"'attempts'\"'\"']]+=1
 if '\"'\"'ANSWER_ABORTED'\"'\"' in (r.get('\"'\"'outcomes'\"'\"') or []):aborted[flow]+=1
 if r['\"'\"'status'\"'\"'] in ('\"'\"'ENV_UNVERIFIABLE'\"'\"','\"'\"'RUN_ERROR'\"'\"'):
  detail=(r.get('\"'\"'detail'\"'\"') or '\"'\"''\"'\"').split('\"'\"'\n'\"'\"')[0]
  errors.append([task,flow,seed,r['\"'\"'status'\"'\"'],detail])
print(json.dumps(dict(n=len(rows),errors=errors,aborted=aborted,viol=viol,status=status)))' experiments/select-flow/gemma2-2b"
2026-12-13T03:41:49+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 scripts/experiments/run-matrix.py --models llama3.2:3b --evidence off --self-check select3,retry2 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath $CP --out experiments/select-flow/llama3.2-3b"
2026-12-13T06:04:46+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && /usr/bin/python3.12 -c 'import json,sys
from pathlib import Path
from collections import Counter
d=Path(sys.argv[1]);rows={}
for l in (d/'\"'\"'runs.jsonl'\"'\"').read_text().splitlines():
 r=json.loads(l);rows[(r['\"'\"'taskId'\"'\"'],r['\"'\"'selfCheck'\"'\"'],r['\"'\"'seed'\"'\"'])]=r
errors=[];aborted=Counter();viol=Counter();status=Counter()
for (task,flow,seed),r in rows.items():
 status[r['\"'\"'status'\"'\"']]+=1
 if flow=='\"'\"'select3'\"'\"' and r['\"'\"'status'\"'\"']=='\"'\"'RULE_VIOLATION'\"'\"':viol[r['\"'\"'attempts'\"'\"']]+=1
 if '\"'\"'ANSWER_ABORTED'\"'\"' in (r.get('\"'\"'outcomes'\"'\"') or []):aborted[flow]+=1
 if r['\"'\"'status'\"'\"'] in ('\"'\"'ENV_UNVERIFIABLE'\"'\"','\"'\"'RUN_ERROR'\"'\"'):
  detail=(r.get('\"'\"'detail'\"'\"') or '\"'\"''\"'\"').split('\"'\"'\n'\"'\"')[0]
  errors.append([task,flow,seed,r['\"'\"'status'\"'\"'],detail])
print(json.dumps(dict(n=len(rows),errors=errors,aborted=aborted,viol=viol,status=status)))' experiments/select-flow/llama3.2-3b"
2026-12-13T06:04:47+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && export JAVA_HOME=\"$HOME/.sdkman/candidates/java/current\" && export PATH=\"$JAVA_HOME/bin:$PATH\" && export PYTHONDONTWRITEBYTECODE=1 && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local && /usr/bin/python3.12 scripts/experiments/select-flow-report.py --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b experiments/select-flow/llama3.2-3b --out experiments/select-flow/report"
2026-12-13T06:05:06+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109 "cd /home/mycom/work/olca-rerun-h3WWDymx/code && /usr/bin/python3.12 -c 'from pathlib import Path
import json,re
root=Path('\"'\"'experiments/select-flow'\"'\"')
for n in ('\"'\"'smoke2'\"'\"','\"'\"'qwen2.5-3b'\"'\"','\"'\"'gemma2-2b'\"'\"','\"'\"'llama3.2-3b'\"'\"'):
 d=root/n
 t=(d/'\"'\"'summary.md'\"'\"').read_text()
 print(n,'\"'\"'section'\"'\"', '\"'\"'## 자체 검증 있음과 없음 비교'\"'\"' in t)
 for f in ['\"'\"'summary.md'\"'\"','\"'\"'summary.json'\"'\"','\"'\"'conditions.json'\"'\"']:
  a=(d/f).read_text()
  hits=sum(any(len(x.strip())>=8 and x.strip() in a for x in p.read_text().splitlines()) for p in d.glob('\"'\"'coding-runs/*/attempt-*/body.txt'\"'\"'))
  print(f,hits,'\"'\"'Solution.java:'\"'\"' in a,'\"'\"'Traceback'\"'\"' in a)
 print('\"'\"'reason types'\"'\"',set('\"'\"'op'\"'\"' if '\"'\"'Unsupported answer operation:'\"'\"' in l else l.split('\"'\"'규칙 위반: '\"'\"')[-1][:10] for l in t.splitlines() if '\"'\"'규칙 위반: '\"'\"' in l))
'"
2026-12-13T06:05:34+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/report/select-flow.md experiments/select-flow/report/select-flow.md
2026-12-13T06:05:35+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/report/select-flow.json experiments/select-flow/report/select-flow.json
2026-12-13T06:05:35+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/smoke2/conditions.json experiments/select-flow/smoke2/conditions.json
2026-12-13T06:05:35+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/smoke2/summary.md experiments/select-flow/smoke2/summary.md
2026-12-13T06:05:36+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/smoke2/summary.json experiments/select-flow/smoke2/summary.json
2026-12-13T06:05:36+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/qwen2.5-3b/conditions.json experiments/select-flow/qwen2.5-3b/conditions.json
2026-12-13T06:05:37+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/qwen2.5-3b/summary.md experiments/select-flow/qwen2.5-3b/summary.md
2026-12-13T06:05:37+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/qwen2.5-3b/summary.json experiments/select-flow/qwen2.5-3b/summary.json
2026-12-13T06:05:37+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/gemma2-2b/conditions.json experiments/select-flow/gemma2-2b/conditions.json
2026-12-13T06:05:38+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/gemma2-2b/summary.md experiments/select-flow/gemma2-2b/summary.md
2026-12-13T06:05:38+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/gemma2-2b/summary.json experiments/select-flow/gemma2-2b/summary.json
2026-12-13T06:05:39+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/llama3.2-3b/conditions.json experiments/select-flow/llama3.2-3b/conditions.json
2026-12-13T06:05:39+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/llama3.2-3b/summary.md experiments/select-flow/llama3.2-3b/summary.md
2026-12-13T06:05:40+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 -i C:\Users\grim6\.ssh\id_ed25519_olca mycom@192.168.0.109:/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/select-flow/llama3.2-3b/summary.json experiments/select-flow/llama3.2-3b/summary.json
~~~~

## Claude의 해석

수치는 커밋된 `experiments/select-flow/report/select-flow.json`에서 다시 확인했습니다. `runs.jsonl`은 커밋되지 않아 실행 단위로는 다시 세지 못했습니다.

### 사전에 정한 기준으로 본 결과

기준(`docs/select-flow.md`): 모델별로 `select3`의 최종 통과 평균이 `retry2`보다 8개 넘게 높으면 재집계가 재현된 것으로 본다.

| 모델 | select3 평균 (시드별) | retry2 평균 (시드별) | 차이 | 기준 |
|---|---|---|---:|---|
| qwen2.5:3b | 39.67 (41, 39, 39) | 27.33 (31, 24, 27) | +12.33 | 넘음 |
| gemma2:2b | 32.0 (33, 30, 33) | 22.67 (18, 25, 25) | +9.33 | 넘음 |
| llama3.2:3b | 29.0 (29, 32, 26) | 22.0 (27, 19, 20) | +7.0 | 못 넘음 |

- 두 모델은 기준을 넘었고 llama3.2:3b는 넘지 못했습니다. 다만 세 모델, 세 시드, 아홉 칸 모두에서 `select3`이 `retry2`보다 높습니다(가장 작은 차이는 llama3.2:3b 시드 201의 29 대 27).
- 1차 통과 수는 두 흐름에서 같습니다(75, 65, 46). 같은 온도·시드의 같은 첫 요청이라 그래야 하고, 실제로 그렇게 나왔습니다. 차이는 전부 2번째 이후에서 생겼습니다.
- 2번째 이후로 통과한 실행: `select3`은 44 / 31 / 41회, `retry2`는 7 / 3 / 20회입니다. 실패 내용을 주고 고치게 하는 것보다 같은 요청으로 새 답을 받는 편이 이 조건에서는 더 많이 통과했습니다.
- 받은 답의 수는 `select3`이 오히려 적습니다(실행당 1.77 / 1.88 / 1.96 대 1.93 / 2.07 / 2.10). 더 많이 불러서 얻은 차이가 아닙니다.

### 같은 과제·시드로 짝지으면

| 모델 | select3만 통과 (문제 수) | retry2만 통과 (문제 수) |
|---|---|---|
| qwen2.5:3b | 40 (20) | 3 (3) |
| gemma2:2b | 28 (19) | 0 (0) |
| llama3.2:3b | 34 (18) | 13 (9) |

llama3.2:3b는 `retry2`만 통과한 짝이 13개로 다른 모델보다 많습니다. 이 모델은 `retry2`에서 고쳐서 통과한 실행이 20회로, 피드백을 받아 고치는 능력이 다른 두 모델보다 낫습니다. 새로 받기와 고치게 하기가 서로 다른 과제를 풉니다.

### 재집계가 예측한 값과 견주면

기록 재집계(시드 101~103, `docs/experiments/2026-12-12-sweep-judge.md`)는 후보 3개에서 qwen2.5:3b 41, gemma2:2b 36, llama3.2:3b 31을 냈습니다. 실제 흐름의 시드별 값은 41·39·39 / 33·30·33 / 29·32·26입니다. 방향과 크기는 재현됐고 조금 낮습니다. 낮아진 원인 중 하나는 재집계가 넣지 않은 것, 곧 규칙 위반 즉시 중단입니다.

### 규칙 위반

`select3`에서 규칙 위반으로 끝난 실행은 7 / 5 / 25회입니다. llama3.2:3b의 25회 중 10회는 2번째나 3번째 후보에서 났습니다. 후보를 더 받을수록 위반 후보를 만날 기회도 늘어납니다. 위반 즉시 중단은 정해진 규칙이라 그대로 두었고, 이 수치는 그 규칙의 비용을 보여 줍니다. `retry2`도 5 / 4 / 22회로 비슷합니다.

### 고른 뒤 비공개 사례에서 떨어진 실행

`select3`: 0 / 7 / 3회. gemma2:2b의 7회는 재집계(1회)보다 많습니다. 공개 사례만으로 고르는 절차의 손실이 모델에 따라 다릅니다. `retry2`도 gemma2:2b에서 6회라 이 모델의 답이 공개 사례에만 맞는 경향으로 보이지만, 본문을 보지 않아 확인하지 못했습니다.

### 생성 중단

관문(smoke2)에서 지난번과 같은 과제·시드의 2번째 요청이 다시 중단됐고, 이번에는 `ANSWER_ABORTED`로 남기고 3번째 후보까지 진행했습니다. 고친 처리가 실제 Ollama 응답에서 동작했습니다. 본 측정 900회에서는 `select3` 1회, `retry2` 0회라 비교에 영향이 없습니다. 검증 불가와 실행 오류는 0입니다.

### 한정

- 온도 0.8, 후보 3개, 3B급 세 모델, 시드 세 개의 결과입니다. 온도와 후보 수는 재집계 결과를 보고 고른 값이고, 이번 측정은 그 선택을 새 시드로 확인한 것입니다.
- 비교 대상은 같은 온도 0.8의 `retry2`입니다. 온도 0의 기존 흐름(재시도 1회)과는 이번에 직접 견주지 않았습니다. 기준선 기록에서 온도 0의 최종 통과는 qwen2.5:3b 29, gemma2:2b 27, llama3.2:3b 35였습니다(Ollama 0.40.21, 시드 101, 재시도 1회). llama3.2:3b는 `select3`의 29가 그보다 낮습니다. 버전·시드·재시도 횟수가 달라 같은 줄에 놓을 수는 없지만, 이 모델에서는 후보 선택이 온도 0의 기존 흐름보다 낫다는 근거가 없습니다.
- Java와 Python 과제는 같은 문제를 공유합니다. 과제 수를 독립 표본으로 읽지 않습니다.
