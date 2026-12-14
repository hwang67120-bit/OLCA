# 공개 사례를 첫 요청에 넣는 흐름 · 관문 36회 및 본 측정 450회

## 1. 환경과 시험

| 항목 | 기록 |
|---|---|
| 측정 커밋 | `a23f5810e9db69ec2b563041c5b364eadde0d2b8` |
| 작업 브랜치 | `claude/pensive-mendel-wqjv1v` |
| Windows | `D:\Code\OLCA` · Ollama 0.40.22 · http://192.168.0.6:11434 |
| 노트북 | `/home/mycom/work/olca-rerun-h3WWDymx/code` · detached HEAD |
| 환경 | /usr/bin/python3.12 · Docker · olca-rerun-verifier:local |
| 조건 | coding-tasks-v2 · 정책 2판 · 온도 0.8 · 근거 꺼짐 · 요청마다 모델 새로 올림 |
| 시험 | 01:15:09~01:23:51 |
| 관문 | 01:24:08~01:38:34 · 시드 201 |
| 본 측정 | 01:38:54~04:26:00 · 시드 201, 211, 221 |
| 집계 | 04:26:19~04:26:21 |

모든 시각은 2026-12-14 KST입니다. 아래 실험 경로는 별도 표시가 없으면 `experiments/public-examples/` 기준입니다. 사용자 지시에 따라 개발자 모니터를 켜지 않았고 해당 브랜치를 사용하거나 병합하지 않았습니다.

| 모델 | digest |
|---|---|
| qwen2.5:3b | 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b |
| gemma2:2b | 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7 |
| llama3.2:3b | a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72 |

출처는 /api/version, /api/tags 및 각 폴더의 conditions.json입니다. 네 폴더 모두 uncommittedChanges가 false입니다.

| 시험 | 전체 | 실패 | 오류 | 건너뜀 |
|---|---:|---:|---:|---:|
| CodingRunCliTest | 15 | 0 | 0 | 0 |
| CodingRunnerTest | 51 | 0 | 0 | 1 |
| PythonCodingRunnerTest | 12 | 0 | 0 | 0 |
| ml/tests | 82 | 0 | 0 | 0 |

Gradle에서 compileJava, compileTestJava, test가 실행됐고 BUILD SUCCESSFUL in 8m 34s가 출력됐습니다. --rerun-tasks는 사용하지 않았습니다. Java 시험 수는 `build/test-results/test/TEST-*CodingRun*.xml`에서 확인했습니다. Python은 6.320초에 OK였습니다.

## 2. 관문 확인

| 항목 | 대조 | 결과 |
|---|---|---|
| a | ENV_UNVERIFIABLE | 0회 |
| a | RUN_ERROR | 0회 |
| b | ex-select3의 examplesShown이 true | 18/18회 |
| b | select3의 examplesShown이 false | 18/18회 |
| c | ex-select3 첫 실행의 예시 표시 | 있음 |
| c | ex-select3에서 예시 표시가 고정된 선언보다 앞에 위치 | 예 |
| c | select3 첫 실행의 예시 표시 | 없음 |
| d | ex-select3에서 공개가 아닌 사례 이름이 포함된 실행 | 0/18회 |
| e | 이전 select3과 최종 상태 일치 | 18/18쌍 |
| e | 이전 select3과 답별 판정 나열 일치 | 18/18쌍 |
| e | 동일 순번 응답 SHA-256 일치 | 36건 |
| e | SHA-256 다름 | 0건 |
| e | 응답 파일 누락 / 짝이 없는 순번 | 0건 / 0건 |

a·b는 smoke/runs.jsonl을 사용했습니다. c·d는 attempt-1/prompt.txt에서 표시와 순서, 각 과제 cases.tsv의 두 번째 열이 public이 아닌 행의 첫 번째 열 포함 여부를 확인했습니다. e는 `experiments/reason-first/smoke2`와 smoke의 select3을 모델·과제로 짝지어 status, outcomes 및 같은 순번의 raw-response.txt 해시를 대조했습니다.

### f. 관문 집계

원본 `smoke-report/select-flow.md`

#### 흐름별

| 모델 | 흐름 | 실행 | 시드 | 최종 통과 평균 (시드별) | 1차 통과 | 통과한 시도 번호별 수 | 냈지만 비공개 실패 | 생성 중단된 후보 | 실행당 받은 답 평균 | 상태별 수 |
|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| gemma2:2b | select3 | 6 | 1 | 2.0 (2) | 1 | 1번째 1, 2번째 1 | 1 | 0 | 2.17 | FAIL_AFTER_RETRY 4, PASS_FIRST_TRY 1, PASS_SELECTED 1 |
| gemma2:2b | ex-select3 | 6 | 1 | 2.0 (2) | 2 | 1번째 2 | 1 | 0 | 2.0 | FAIL_AFTER_RETRY 4, PASS_FIRST_TRY 2 |
| llama3.2:3b | select3 | 6 | 1 | 2.0 (2) | 1 | 1번째 1, 3번째 1 | 1 | 0 | 2.17 | FAIL_AFTER_RETRY 2, PASS_FIRST_TRY 1, PASS_SELECTED 1, RULE_VIOLATION 2 |
| llama3.2:3b | ex-select3 | 6 | 1 | 6.0 (6) | 6 | 1번째 6 | 0 | 0 | 1.0 | PASS_FIRST_TRY 6 |
| qwen2.5:3b | select3 | 6 | 1 | 3.0 (3) | 3 | 1번째 3 | 0 | 0 | 1.67 | FAIL_AFTER_RETRY 2, PASS_FIRST_TRY 3, RULE_VIOLATION 1 |
| qwen2.5:3b | ex-select3 | 6 | 1 | 3.0 (3) | 2 | 1번째 2, 2번째 1 | 0 | 0 | 1.83 | FAIL_AFTER_RETRY 2, PASS_FIRST_TRY 2, PASS_SELECTED 1, RULE_VIOLATION 1 |

#### 같은 과제·시드끼리

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 통과 | A만 통과 (문제 수) | B만 통과 (문제 수) | 시드별 통과 A : B |
|---|---|---|---:|---:|---|---|---|
| gemma2:2b | ex-select3 | select3 | 6 | 2 | 0 (0) | 0 (0) | 201 → 2 : 2 |
| llama3.2:3b | ex-select3 | select3 | 6 | 2 | 4 (4) | 0 (0) | 201 → 6 : 2 |
| qwen2.5:3b | ex-select3 | select3 | 6 | 3 | 0 (0) | 0 (0) | 201 → 3 : 3 |

#### 1번째 답만 놓고 (같은 과제·시드끼리)

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 1차 통과 | A만 1차 통과 | B만 1차 통과 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | ex-select3 | select3 | 6 | 1 | 1 | 0 |
| llama3.2:3b | ex-select3 | select3 | 6 | 1 | 5 | 0 |
| qwen2.5:3b | ex-select3 | select3 | 6 | 2 | 0 | 1 |

#### 응답 쪽 기록

| 모델 | 흐름 | 길이 제한에 잘린 응답 | 응답 하나의 평균 출력 토큰 | 형식 오류가 난 답 | 말로 먼저로 기록된 실행 | 예시를 넣었다고 기록된 실행 | 사례 값을 베낀 것으로 의심된 실행 |
|---|---|---:|---:|---:|---:|---:|---:|
| gemma2:2b | select3 | 0 | 72.0 | 0 | 0 | 0 | 1 |
| gemma2:2b | ex-select3 | 0 | 94.7 | 0 | 0 | 6 | 1 |
| llama3.2:3b | select3 | 0 | 81.8 | 0 | 0 | 0 | 1 |
| llama3.2:3b | ex-select3 | 0 | 93.7 | 0 | 0 | 6 | 0 |
| qwen2.5:3b | select3 | 0 | 54.9 | 3 | 0 | 0 | 0 |
| qwen2.5:3b | ex-select3 | 0 | 73.5 | 3 | 0 | 6 | 0 |

## 3. 폴더별 실행 수와 상태

실행 수는 각 runs.jsonl의 줄 수입니다. 상태별 수는 같은 파일의 status를 기준으로 셌습니다. 본 측정은 ex-select3만 실행했습니다.

| 폴더 | 시작 | 종료 | 줄 수 | PASS_FIRST_TRY | PASS_SELECTED | FAIL_AFTER_RETRY | RULE_VIOLATION | ENV_UNVERIFIABLE | RUN_ERROR |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| smoke | 01:24:08 | 01:38:34 | 36 | 15 | 3 | 14 | 4 | 0 | 0 |
| qwen2.5-3b | 01:38:54 | 02:28:29 | 150 | 78 | 37 | 20 | 15 | 0 | 0 |
| gemma2-2b | 02:28:29 | 03:30:24 | 150 | 64 | 25 | 54 | 7 | 0 | 0 |
| llama3.2-3b | 03:30:24 | 04:26:00 | 150 | 57 | 43 | 35 | 15 | 0 | 0 |

## 4. 본 측정 집계

흐름 대조에는 cddce22의 select3과 plan-select3, a23f581의 ex-select3이 포함됩니다. 나머지 세 집계는 신규 측정 폴더만 사용했습니다.

### 흐름별 비교

원본 `report/select-flow.md`

#### 흐름별

| 모델 | 흐름 | 실행 | 시드 | 최종 통과 평균 (시드별) | 1차 통과 | 통과한 시도 번호별 수 | 냈지만 비공개 실패 | 생성 중단된 후보 | 실행당 받은 답 평균 | 상태별 수 |
|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| gemma2:2b | select3 | 150 | 3 | 32.0 (33, 30, 33) | 65 | 1번째 65, 2번째 18, 3번째 13 | 7 | 0 | 1.88 | FAIL_AFTER_RETRY 49, PASS_FIRST_TRY 65, PASS_SELECTED 31, RULE_VIOLATION 5 |
| gemma2:2b | ex-select3 | 150 | 3 | 29.67 (33, 26, 30) | 64 | 1번째 64, 2번째 15, 3번째 10 | 4 | 0 | 1.95 | FAIL_AFTER_RETRY 54, PASS_FIRST_TRY 64, PASS_SELECTED 25, RULE_VIOLATION 7 |
| gemma2:2b | plan-select3 | 150 | 3 | 32.67 (32, 35, 31) | 73 | 1번째 73, 2번째 17, 3번째 8 | 6 | 0 | 1.84 | FAIL_AFTER_RETRY 52, PASS_FIRST_TRY 73, PASS_SELECTED 25 |
| llama3.2:3b | select3 | 150 | 3 | 29.0 (29, 32, 26) | 46 | 1번째 46, 2번째 29, 3번째 12 | 3 | 0 | 1.96 | FAIL_AFTER_RETRY 38, PASS_FIRST_TRY 46, PASS_SELECTED 41, RULE_VIOLATION 25 |
| llama3.2:3b | ex-select3 | 150 | 3 | 33.33 (35, 33, 32) | 57 | 1번째 57, 2번째 24, 3번째 19 | 2 | 0 | 1.89 | FAIL_AFTER_RETRY 35, PASS_FIRST_TRY 57, PASS_SELECTED 43, RULE_VIOLATION 15 |
| llama3.2:3b | plan-select3 | 150 | 3 | 24.67 (22, 24, 28) | 40 | 1번째 40, 2번째 20, 3번째 14 | 2 | 0 | 2.09 | FAIL_AFTER_RETRY 55, PASS_FIRST_TRY 40, PASS_SELECTED 34, RULE_VIOLATION 21 |
| qwen2.5:3b | select3 | 150 | 3 | 39.67 (41, 39, 39) | 75 | 1번째 75, 2번째 26, 3번째 18 | 0 | 1 | 1.77 | FAIL_AFTER_RETRY 24, PASS_FIRST_TRY 75, PASS_SELECTED 44, RULE_VIOLATION 7 |
| qwen2.5:3b | ex-select3 | 150 | 3 | 38.33 (37, 36, 42) | 78 | 1번째 78, 2번째 24, 3번째 13 | 1 | 0 | 1.61 | FAIL_AFTER_RETRY 20, PASS_FIRST_TRY 78, PASS_SELECTED 37, RULE_VIOLATION 15 |
| qwen2.5:3b | plan-select3 | 150 | 3 | 41.67 (44, 41, 40) | 90 | 1번째 90, 2번째 23, 3번째 12 | 4 | 0 | 1.51 | FAIL_AFTER_RETRY 15, PASS_FIRST_TRY 90, PASS_SELECTED 35, RULE_VIOLATION 10 |

#### 같은 과제·시드끼리

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 통과 | A만 통과 (문제 수) | B만 통과 (문제 수) | 시드별 통과 A : B |
|---|---|---|---:|---:|---|---|---|
| gemma2:2b | plan-select3 | select3 | 150 | 81 | 17 (11) | 15 (9) | 201 → 32 : 33, 211 → 35 : 30, 221 → 31 : 33 |
| gemma2:2b | ex-select3 | select3 | 150 | 74 | 15 (12) | 22 (14) | 201 → 33 : 33, 211 → 26 : 30, 221 → 30 : 33 |
| llama3.2:3b | plan-select3 | select3 | 150 | 48 | 26 (16) | 39 (18) | 201 → 22 : 29, 211 → 24 : 32, 221 → 28 : 26 |
| llama3.2:3b | ex-select3 | select3 | 150 | 67 | 33 (18) | 20 (16) | 201 → 35 : 29, 211 → 33 : 32, 221 → 32 : 26 |
| qwen2.5:3b | plan-select3 | select3 | 150 | 109 | 16 (11) | 10 (8) | 201 → 44 : 41, 211 → 41 : 39, 221 → 40 : 39 |
| qwen2.5:3b | ex-select3 | select3 | 150 | 100 | 15 (11) | 19 (15) | 201 → 37 : 41, 211 → 36 : 39, 221 → 42 : 39 |

#### 1번째 답만 놓고 (같은 과제·시드끼리)

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 1차 통과 | A만 1차 통과 | B만 1차 통과 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | select3 | 150 | 48 | 25 | 17 |
| gemma2:2b | ex-select3 | select3 | 150 | 40 | 24 | 25 |
| llama3.2:3b | plan-select3 | select3 | 150 | 12 | 28 | 34 |
| llama3.2:3b | ex-select3 | select3 | 150 | 26 | 31 | 20 |
| qwen2.5:3b | plan-select3 | select3 | 150 | 60 | 30 | 15 |
| qwen2.5:3b | ex-select3 | select3 | 150 | 45 | 33 | 30 |

#### 응답 쪽 기록

| 모델 | 흐름 | 길이 제한에 잘린 응답 | 응답 하나의 평균 출력 토큰 | 형식 오류가 난 답 | 말로 먼저로 기록된 실행 | 예시를 넣었다고 기록된 실행 | 사례 값을 베낀 것으로 의심된 실행 |
|---|---|---:|---:|---:|---:|---:|---:|
| gemma2:2b | select3 | 0 | 102.2 | 8 | 0 | 0 | 7 |
| gemma2:2b | ex-select3 | 0 | 102.4 | 1 | 0 | 150 | 4 |
| gemma2:2b | plan-select3 | 0 | 108.4 | 0 | 150 | 0 | 6 |
| llama3.2:3b | select3 | 1 | 92.3 | 25 | 0 | 0 | 3 |
| llama3.2:3b | ex-select3 | 1 | 87.6 | 23 | 0 | 150 | 2 |
| llama3.2:3b | plan-select3 | 10 | 169.7 | 28 | 150 | 0 | 2 |
| qwen2.5:3b | select3 | 0 | 88.3 | 51 | 0 | 0 | 0 |
| qwen2.5:3b | ex-select3 | 0 | 96.7 | 10 | 0 | 150 | 1 |
| qwen2.5:3b | plan-select3 | 0 | 124.0 | 5 | 150 | 0 | 4 |

### 미통과 과제

원본 `unsolved/unsolved.md`

#### 모델별 못 푼 칸

| 모델 | 못 푼 칸 | 값이 틀림 | 실행된 답 없음 | 섞임 |
|---|---:|---:|---:|---:|
| gemma2:2b | 13 | 11 | 0 | 2 |
| llama3.2:3b | 6 | 1 | 1 | 4 |
| qwen2.5:3b | 4 | 2 | 1 | 1 |

#### 못 푼 칸마다

| 모델 | 과제 | 분류 | 실행이 끝난 모양 | 후보별 판정 (후보 수) | 1번째 답의 틀린 공개 사례 수 | 마지막 답의 틀린 공개 사례 수 | 같은 답을 다시 낸 실행 |
|---|---|---|---|---|---|---|---:|
| gemma2:2b | java-insert-position | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 2, 3, 3 | 3, 3, 3 | 0 |
| gemma2:2b | java-is-palindrome | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 5 (5) | 0, 4, 0 | 0, 0, 0 | 0 |
| gemma2:2b | java-most-frequent | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 3, 3, 3 | 0 |
| gemma2:2b | java-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 3, 2 | 2, 1, 2 | 0 |
| gemma2:2b | java-second-largest | 섞임 | 사례 실패 2, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 6 (7) | -, 3, 3 | -, 5, 4 | 0 |
| gemma2:2b | java-two-sum-indices | 섞임 | 사례 실패 1, 형식 위반 2 | RULE_VIOLATION 2, TESTS_FAILED 6 (8) | 1, 1, 1 | -, -, 1 | 0 |
| gemma2:2b | python-insert-position | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 2, 3 | 3, 3, 4 | 0 |
| gemma2:2b | python-local-peaks | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 5, 4, 1 | 4, 4, 5 | 1 |
| gemma2:2b | python-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | python-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 2, 2 | 2, 2, 2 | 0 |
| gemma2:2b | python-second-largest | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 4, 4, 4 | 5, 3, 4 | 0 |
| gemma2:2b | python-smallest-missing-positive | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 2, 3 | 5, 5, 3 | 0 |
| gemma2:2b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 5, 5, 5 | 5, 5, 5 | 0 |
| llama3.2:3b | java-chunk-sums | 섞임 | 사례 실패 1, 연산 제한 위반 1, 한 번도 실행 안 됨 1 | COMPILE_ERROR 2, FORMAT_ERROR 3, RULE_VIOLATION 1, TESTS_FAILED 2, TIMEOUT 1 (9) | 4, 0, - | -, -, - | 0 |
| llama3.2:3b | java-most-frequent | 섞임 | 사례 실패 2, 연산 제한 위반 1 | COMPILE_ERROR 2, RULE_VIOLATION 1, TESTS_FAILED 5 (8) | 1, 2, - | -, -, 1 | 0 |
| llama3.2:3b | java-two-sum-indices | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 2, FORMAT_ERROR 2, TESTS_FAILED 5 (9) | 3, -, - | 3, -, 1 | 0 |
| llama3.2:3b | java-unique-only | 섞임 | 사례 실패 2, 형식 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 6 (7) | 3, -, 3 | 3, -, 3 | 0 |
| llama3.2:3b | python-most-frequent | 실행된 답 없음 | 연산 제한 위반 3 | FORMAT_ERROR 1, RULE_VIOLATION 3 (4) | -, -, - | -, -, - | 0 |
| llama3.2:3b | python-unique-only | 섞임 | 사례 실패 2, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 6 (7) | 3, -, 3 | 3, -, 6 | 0 |
| qwen2.5:3b | java-most-frequent | 섞임 | 사례 실패 2, 연산 제한 위반 1 | COMPILE_ERROR 2, RULE_VIOLATION 1, TESTS_FAILED 6 (9) | 3, -, - | 3, -, 3 | 0 |
| qwen2.5:3b | java-rotate-left | 실행된 답 없음 | 연산 제한 위반 3 | RULE_VIOLATION 3 (3) | -, -, - | -, -, - | 0 |
| qwen2.5:3b | python-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 1, 3 | 3, 1, 3 | 0 |
| qwen2.5:3b | python-smallest-missing-positive | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 6, TESTS_FAILED 3 (9) | 3, -, - | -, 1, 1 | 0 |

#### 문제별 통과 (Java와 Python을 합침)

| 문제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| chunk-sums | 5/6 | 2/6 | 5/6 |
| collapse-runs | 5/6 | 4/6 | 5/6 |
| count-distinct | 5/6 | 5/6 | 6/6 |
| count-greater | 6/6 | 4/6 | 5/6 |
| dedupe-first-occurrence | 4/6 | 4/6 | 5/6 |
| evens-first | 3/6 | 4/6 | 6/6 |
| has-pair-sum | 6/6 | 5/6 | 5/6 |
| insert-position | 0/6 | 4/6 | 6/6 |
| is-palindrome | 3/6 | 4/6 | 6/6 |
| is-sorted | 6/6 | 4/6 | 5/6 |
| local-peaks | 3/6 | 5/6 | 5/6 |
| longest-run | 5/6 | 6/6 | 4/6 |
| majority-value | 4/6 | 4/6 | 6/6 |
| max-adjacent-diff | 1/6 | 5/6 | 6/6 |
| most-frequent | 3/6 | 0/6 | 2/6 |
| prefix-max | 3/6 | 4/6 | 5/6 |
| remove-value | 6/6 | 5/6 | 4/6 |
| rotate-left | 0/6 | 5/6 | 0/6 |
| running-sum | 5/6 | 6/6 | 4/6 |
| second-largest | 0/6 | 5/6 | 4/6 |
| smallest-missing-positive | 1/6 | 4/6 | 3/6 |
| sum-evens | 6/6 | 5/6 | 5/6 |
| swap-pairs | 1/6 | 5/6 | 4/6 |
| two-sum-indices | 3/6 | 1/6 | 4/6 |
| unique-only | 5/6 | 0/6 | 5/6 |

#### 과제별 통과

| 과제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| java-chunk-sums | 2/3 | 0/3 | 2/3 |
| java-collapse-runs | 2/3 | 1/3 | 2/3 |
| java-count-distinct | 2/3 | 3/3 | 3/3 |
| java-count-greater | 3/3 | 2/3 | 2/3 |
| java-dedupe-first-occurrence | 1/3 | 2/3 | 2/3 |
| java-evens-first | 1/3 | 2/3 | 3/3 |
| java-has-pair-sum | 3/3 | 2/3 | 3/3 |
| java-insert-position | 0/3 | 2/3 | 3/3 |
| java-is-palindrome | 0/3 | 2/3 | 3/3 |
| java-is-sorted | 3/3 | 3/3 | 2/3 |
| java-local-peaks | 3/3 | 2/3 | 2/3 |
| java-longest-run | 2/3 | 3/3 | 1/3 |
| java-majority-value | 1/3 | 1/3 | 3/3 |
| java-max-adjacent-diff | 1/3 | 3/3 | 3/3 |
| java-most-frequent | 0/3 | 0/3 | 0/3 |
| java-prefix-max | 1/3 | 2/3 | 2/3 |
| java-remove-value | 3/3 | 2/3 | 1/3 |
| java-rotate-left | 0/3 | 2/3 | 0/3 |
| java-running-sum | 2/3 | 3/3 | 1/3 |
| java-second-largest | 0/3 | 2/3 | 1/3 |
| java-smallest-missing-positive | 1/3 | 2/3 | 3/3 |
| java-sum-evens | 3/3 | 3/3 | 2/3 |
| java-swap-pairs | 1/3 | 2/3 | 2/3 |
| java-two-sum-indices | 0/3 | 0/3 | 3/3 |
| java-unique-only | 2/3 | 0/3 | 3/3 |
| python-chunk-sums | 3/3 | 2/3 | 3/3 |
| python-collapse-runs | 3/3 | 3/3 | 3/3 |
| python-count-distinct | 3/3 | 2/3 | 3/3 |
| python-count-greater | 3/3 | 2/3 | 3/3 |
| python-dedupe-first-occurrence | 3/3 | 2/3 | 3/3 |
| python-evens-first | 2/3 | 2/3 | 3/3 |
| python-has-pair-sum | 3/3 | 3/3 | 2/3 |
| python-insert-position | 0/3 | 2/3 | 3/3 |
| python-is-palindrome | 3/3 | 2/3 | 3/3 |
| python-is-sorted | 3/3 | 1/3 | 3/3 |
| python-local-peaks | 0/3 | 3/3 | 3/3 |
| python-longest-run | 3/3 | 3/3 | 3/3 |
| python-majority-value | 3/3 | 3/3 | 3/3 |
| python-max-adjacent-diff | 0/3 | 2/3 | 3/3 |
| python-most-frequent | 3/3 | 0/3 | 2/3 |
| python-prefix-max | 2/3 | 2/3 | 3/3 |
| python-remove-value | 3/3 | 3/3 | 3/3 |
| python-rotate-left | 0/3 | 3/3 | 0/3 |
| python-running-sum | 3/3 | 3/3 | 3/3 |
| python-second-largest | 0/3 | 3/3 | 3/3 |
| python-smallest-missing-positive | 0/3 | 2/3 | 0/3 |
| python-sum-evens | 3/3 | 2/3 | 3/3 |
| python-swap-pairs | 0/3 | 3/3 | 2/3 |
| python-two-sum-indices | 3/3 | 1/3 | 1/3 |
| python-unique-only | 3/3 | 0/3 | 2/3 |

### 차단 사유

원본 `blocked/blocked.md`

#### 모델·언어별

| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |
|---|---|---:|---:|---|
| gemma2:2b | java | 153 | 9 | 규칙: 메서드 범위를 닫고 코드를 추가 3, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 2, 규칙: 허용되지 않은 연산 2, 컴파일 오류 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| gemma2:2b | python | 140 | 1 | 컴파일 오류 1 |
| llama3.2:3b | java | 140 | 50 | 규칙: 고정 선언을 바꿈 1, 규칙: 메서드 범위를 닫고 코드를 추가 2, 규칙: 허용되지 않은 연산 3, 컴파일 오류 27, 형식: 선언에서 지정자가 빠짐 15, 형식: 코드 블록이 닫히지 않음 2 |
| llama3.2:3b | python | 144 | 17 | 규칙: 고정 선언을 바꿈 3, 규칙: 허용되지 않은 연산 6, 컴파일 오류 2, 형식: 본문 구간 밖을 다르게 보냄 4, 형식: 코드 블록이 닫히지 않음 2 |
| qwen2.5:3b | java | 115 | 25 | 규칙: 고정 선언을 바꿈 6, 규칙: 허용되지 않은 연산 8, 컴파일 오류 9, 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python | 126 | 9 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 형식: 본문 구간 밖을 다르게 보냄 8 |

#### 막힌 연산의 이름

| 모델 | 언어 | 이름별 답 수 |
|---|---|---|
| gemma2:2b | java | `java/util/Collections.nCopies` 1, `java/util/Optional.get` 1 |
| llama3.2:3b | java | `java/lang/RuntimeException` 2, `java/util/List.removeIf` 1 |
| llama3.2:3b | python | `indirect or unsupported call` 3, `ImportFrom` 1, `_` 1, `values` 1 |
| qwen2.5:3b | java | `java/util/Collections.rotate` 3, `java/util/ArrayList.removeIf` 1, `java/util/Collections.nCopies` 1, `java/util/Comparator.reverseOrder` 1, `java/util/List.forEach` 1, `java/util/Map.values` 1 |

#### 본문 구간 밖을 다르게 보낸 답

| 모델 | 언어 | 답 | 달랐던 자리별 수 |
|---|---|---:|---|
| gemma2:2b | java | 1 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 1 |
| llama3.2:3b | python | 4 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 1, 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 2, 시작 표시 위쪽: 답안 파일에 없는 줄이 있음 1, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 2 |
| qwen2.5:3b | java | 2 | 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 2, 시작 표시 위쪽: 답안 파일에 없는 줄이 있음 1, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 1 |
| qwen2.5:3b | python | 8 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 2, 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 5, 시작 표시 위쪽: 답안 파일에 없는 줄이 있음 1, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 5 |

#### 규칙 위반으로 끝난 실행

| 모델 | 실행 | 받지 못한 후보 |
|---|---:|---:|
| gemma2:2b | 7 | 10 |
| llama3.2:3b | 15 | 24 |
| qwen2.5:3b | 15 | 27 |

#### 과제별 (사례를 돌지 못한 답이 있는 칸)

| 모델 | 과제 | 통과 / 실행 | 사유별 수 |
|---|---|---:|---|
| gemma2:2b | java-collapse-runs | 2/3 | 규칙: 허용되지 않은 연산 1 |
| gemma2:2b | java-count-distinct | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| gemma2:2b | java-has-pair-sum | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| gemma2:2b | java-insert-position | 0/3 | 컴파일 오류 1 |
| gemma2:2b | java-second-largest | 0/3 | 규칙: 허용되지 않은 연산 1 |
| gemma2:2b | java-smallest-missing-positive | 1/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| gemma2:2b | java-two-sum-indices | 0/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| gemma2:2b | java-unique-only | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| gemma2:2b | python-swap-pairs | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | java-chunk-sums | 0/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 2, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-collapse-runs | 1/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-count-distinct | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-count-greater | 2/3 | 컴파일 오류 3, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-dedupe-first-occurrence | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-evens-first | 2/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-has-pair-sum | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | java-insert-position | 2/3 | 컴파일 오류 4 |
| llama3.2:3b | java-local-peaks | 2/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-majority-value | 1/3 | 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 2 |
| llama3.2:3b | java-prefix-max | 2/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-remove-value | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | java-rotate-left | 2/3 | 컴파일 오류 2 |
| llama3.2:3b | java-running-sum | 3/3 | 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-second-largest | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-smallest-missing-positive | 2/3 | 컴파일 오류 2 |
| llama3.2:3b | java-sum-evens | 3/3 | 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-swap-pairs | 2/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 3 |
| llama3.2:3b | java-two-sum-indices | 0/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-unique-only | 0/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-count-greater | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | python-dedupe-first-occurrence | 2/3 | 규칙: 허용되지 않은 연산 1, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-evens-first | 2/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-insert-position | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 3, 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-prefix-max | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-second-largest | 3/3 | 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-smallest-missing-positive | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | python-sum-evens | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-swap-pairs | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-two-sum-indices | 1/3 | 규칙: 고정 선언을 바꿈 2 |
| llama3.2:3b | python-unique-only | 0/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-chunk-sums | 2/3 | 규칙: 고정 선언을 바꿈 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | java-count-greater | 2/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-dedupe-first-occurrence | 2/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-local-peaks | 2/3 | 컴파일 오류 1 |
| qwen2.5:3b | java-longest-run | 1/3 | 규칙: 고정 선언을 바꿈 2 |
| qwen2.5:3b | java-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 2 |
| qwen2.5:3b | java-prefix-max | 2/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1 |
| qwen2.5:3b | java-remove-value | 1/3 | 컴파일 오류 1 |
| qwen2.5:3b | java-rotate-left | 0/3 | 규칙: 허용되지 않은 연산 3 |
| qwen2.5:3b | java-running-sum | 1/3 | 규칙: 고정 선언을 바꿈 2 |
| qwen2.5:3b | java-second-largest | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | java-smallest-missing-positive | 3/3 | 컴파일 오류 1 |
| qwen2.5:3b | java-sum-evens | 2/3 | 규칙: 고정 선언을 바꿈 1 |
| qwen2.5:3b | java-swap-pairs | 2/3 | 컴파일 오류 2 |
| qwen2.5:3b | python-chunk-sums | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python-has-pair-sum | 2/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| qwen2.5:3b | python-smallest-missing-positive | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |

### 시간

원본 `time/time.md`

#### 모델·흐름·언어별 합계

| 모델 | 흐름 | 언어 | 실행 | 받은 답 | 실행당 초 | 전체 초 | 모델 초 | 판정 초 | 나머지 초 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| gemma2:2b | ex-select3 | java | 75 | 153 | 31.5 | 2365.5 | 779.5 | 1441.4 | 144.6 |
| gemma2:2b | ex-select3 | python | 75 | 140 | 18.0 | 1348.9 | 575.5 | 630.8 | 142.6 |
| llama3.2:3b | ex-select3 | java | 75 | 140 | 27.0 | 2023.4 | 668.7 | 1211.2 | 143.4 |
| llama3.2:3b | ex-select3 | python | 75 | 144 | 17.5 | 1311.9 | 601.6 | 566.3 | 144.0 |
| qwen2.5:3b | ex-select3 | java | 75 | 115 | 23.7 | 1780.5 | 537.5 | 1100.2 | 142.8 |
| qwen2.5:3b | ex-select3 | python | 75 | 126 | 15.9 | 1193.5 | 525.9 | 524.7 | 142.9 |

#### 요청 하나에 드는 시간 (초)

| 모델 | 흐름 | 언어 | 요청 | 모델 내리기 | 요청~응답 | 그중 모델 올리기 | 그중 프롬프트 읽기 | 그중 답 생성 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| gemma2:2b | ex-select3 | java | 153 | 1.53 | 3.56 | 2.07 | 0.17 | 1.25 |
| gemma2:2b | ex-select3 | python | 140 | 1.15 | 2.96 | 2.1 | 0.17 | 0.62 |
| llama3.2:3b | ex-select3 | java | 140 | 1.64 | 3.13 | 1.92 | 0.22 | 0.94 |
| llama3.2:3b | ex-select3 | python | 144 | 1.12 | 3.06 | 2.0 | 0.21 | 0.78 |
| qwen2.5:3b | ex-select3 | java | 115 | 1.29 | 3.39 | 1.92 | 0.23 | 1.17 |
| qwen2.5:3b | ex-select3 | python | 126 | 1.16 | 3.01 | 2.0 | 0.23 | 0.71 |

#### 판정 하나에 드는 시간 (초)

| 모델 | 흐름 | 언어 | 판정 | 이미지 확인·도구 버전 | 준비 | 답안 컴파일·실행 | 비교 |
|---|---|---|---:|---:|---:|---:|---:|
| gemma2:2b | ex-select3 | java | 147 | 3.24 | 0.77 | 5.02 | 0.77 |
| gemma2:2b | ex-select3 | python | 140 | 1.24 | 0.85 | 1.61 | 0.8 |
| llama3.2:3b | ex-select3 | java | 120 | 3.84 | 0.77 | 4.86 | 0.62 |
| llama3.2:3b | ex-select3 | python | 135 | 1.19 | 0.76 | 1.5 | 0.74 |
| qwen2.5:3b | ex-select3 | java | 107 | 4.02 | 0.81 | 4.82 | 0.63 |
| qwen2.5:3b | ex-select3 | python | 117 | 1.37 | 0.81 | 1.52 | 0.79 |

## 5. 예상과 다른 점 및 미실행 항목

- 노트북의 이전 측정 runs.jsonl 네 파일은 과거 게시 사본과 해시가 달랐습니다. 임시 복제본에서 병합을 확인한 뒤 기존 reason-first 경로의 새 추적 대상 30개에만 병합 시 제외 규칙을 적용했습니다. 병합 전후 30개 모두 SHA-256, 수정 시각, 파일 번호가 같았습니다. 임시 규칙 파일은 제거했고 노트북 인덱스의 30개 경로에는 skip-worktree 표시가 남아 있습니다.
- 집계는 모두 노트북 원본으로 실행했습니다. Windows 커밋 사본의 runs.jsonl에서 답안 줄을 인용한 detail만 생략 표시로 바꿨습니다. 행 순서와 다른 필드는 유지했습니다.
- 본 측정 중 중단이나 재시작은 없었습니다. 지정된 시험에서 건너뜀 1건이 있었고 요청한 실행과 집계를 모두 마쳤습니다.
- 집계 후 원격 브랜치에 82c75f7이 추가된 것을 확인했습니다. Windows에 이 커밋을 빨리 감기로 반영한 후 결과를 추가했습니다. 노트북의 측정 커밋은 a23f581입니다.

| 폴더 | 컴파일 오류 상세 생략 | 형식 오류 인용 생략 |
|---|---:|---:|
| smoke | 0 | 1 |
| qwen2.5-3b | 1 | 1 |
| gemma2-2b | 0 | 0 |
| llama3.2-3b | 7 | 0 |

## 6. 명령과 종료 코드

다음 저장소 준비, 시험, 관문, 대조, 본 측정, 집계, 결과 전송 명령의 종료 코드는 모두 0입니다. Windows에서 g는 git -c safe.directory=D:/Code/OLCA입니다.

### Windows 준비

~~~text
g status --short
g rev-parse --abbrev-ref HEAD
g diff --stat
g status --porcelain --untracked-files=no
g fetch origin claude/pensive-mendel-wqjv1v
g merge --ff-only a23f581
g rev-parse HEAD
g bundle create $src HEAD ^cddce22
scp -o BatchMode=yes -i $key $src ${target}:/tmp/olca-a23f581-89p4bbwmt4l.bundle
~~~

브랜치명은 claude/pensive-mendel-wqjv1v였고 diff --stat 및 추적 파일 상태 출력은 비어 있었습니다. status --short 출력은 다음과 같습니다.

~~~text
?? .codex-attachments/
?? ollama-install.sh
~~~

### 노트북 병합

~~~sh
cd /home/mycom/work/olca-rerun-h3WWDymx/code
git rev-parse HEAD
git status -sb -uno
git fetch /tmp/olca-a23f581-89p4bbwmt4l.bundle HEAD
git diff --name-only HEAD FETCH_HEAD -- experiments/reason-first
~~~

다음은 임시 복제본에서 제외 규칙 검증 후 실제 실험 사본에서 실행한 `/usr/bin/python3.12 -B -c`의 인자입니다.

~~~python
from pathlib import Path
import subprocess as sp,hashlib
def git(*a):return sp.check_output(["git",*a],text=True).strip()
assert git("rev-parse","HEAD")=="cddce220085646e724bccc6b25f9178c81c74c59"
assert git("rev-parse","FETCH_HEAD")=="a23f5810e9db69ec2b563041c5b364eadde0d2b8"
assert not git("status","--porcelain","-uno")
files=git("diff","--name-only","HEAD","FETCH_HEAD","--","experiments/reason-first").splitlines()
assert len(files)==30 and files==git("diff","--diff-filter=A","--name-only","HEAD","FETCH_HEAD","--","experiments/reason-first").splitlines()
def snap():
 return {f:[hashlib.sha256(Path(f).read_bytes()).hexdigest(),Path(f).stat().st_mtime_ns,Path(f).stat().st_ino] for f in files}
before=snap()
sparse=Path(".git/info/sparse-checkout")
with sparse.open("x") as fp:fp.write("/*\n"+"".join("!/"+f+"\n" for f in files))
try:
 sp.run(["git","-c","core.sparseCheckout=true","-c","core.sparseCheckoutCone=false","merge","--ff-only","--no-overwrite-ignore","FETCH_HEAD"],check=True,stdout=sp.PIPE)
finally:
 sparse.unlink()
assert snap()==before
print("unchanged",len(files),git("rev-parse","HEAD"),git("status","-sb","-uno"))
print("skip-worktree",sum(l.startswith("S ") for l in git("ls-files","-t","experiments/reason-first").splitlines()))
assert not git("status","--porcelain","-uno")
assert not Path("experiments/public-examples").exists()
~~~

### 노트북 환경, 시험 및 관문

~~~sh
set -eo pipefail
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"; export PATH="$JAVA_HOME/bin:$PATH"; export PYTHONDONTWRITEBYTECODE=1; export VERIFY_IMAGE_NAME=olca-rerun-verifier:local;
./gradlew --offline test --tests '*CodingRun*'
/usr/bin/python3.12 -c 'from pathlib import Path; import xml.etree.ElementTree as E; print([(x.get("name"),x.get("tests"),x.get("failures"),x.get("errors"),x.get("skipped")) for x in [E.parse(f).getroot() for f in Path("build/test-results/test").glob("TEST-*CodingRun*.xml")]])'
/usr/bin/python3.12 -m unittest discover -s ml/tests -p "test_*.py" 2>&1 | tail -7
curl -fsS http://192.168.0.6:11434/api/version; echo; curl -fsS http://192.168.0.6:11434/api/tags | /usr/bin/python3.12 -c 'import json,sys; print({x["name"]:x["digest"] for x in json.load(sys.stdin)["models"] if x["name"] in ("qwen2.5:3b","gemma2:2b","llama3.2:3b")})'
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
test -n "$CP"
date -Is
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models qwen2.5:3b,gemma2:2b,llama3.2:3b --evidence off --self-check select3,ex-select3 --fresh-model --temperature 0.8 --seeds 201 --tasks python-smallest-missing-positive,java-rotate-left,python-rotate-left,java-is-palindrome,python-chunk-sums,java-count-distinct --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/public-examples/smoke
date -Is
wc -l experiments/public-examples/smoke/runs.jsonl
/usr/bin/python3.12 ml/run.py analysis.select_flow_report --runs experiments/public-examples/smoke --out experiments/public-examples/smoke-report | wc -l
~~~

관문 대조에 사용한 `/usr/bin/python3.12 -c`의 인자입니다.

~~~python
from pathlib import Path
from collections import Counter
import hashlib,json
a,b=Path("experiments/reason-first/smoke2"),Path("experiments/public-examples/smoke")
def read(d):return list(map(json.loads,(d/"runs.jsonl").read_text().splitlines()))
def select(rows):return {(x["model"],x["taskId"]):x for x in rows if x["selfCheck"]=="select3"}
def loc(d,x):return d/"coding-runs"/x["runId"]
def prompt(x):return (loc(b,x)/"attempt-1/prompt.txt").read_text()
rows=read(b)
old,new=select(read(a)),select(rows)
ex=[x for x in rows if x["selfCheck"]=="ex-select3"]
assert len(rows)==36 and len(old)==len(new)==len(ex)==18 and old.keys()==new.keys()
info={"states":dict(Counter(x["status"] for x in rows)),"true":sum(x.get("examplesShown") is True for x in ex),"false":sum(x.get("examplesShown") is False for x in new.values()),"hidden":0,"pairs":len(old),"status":0,"outcomes":0,"same":0,"diff":0,"missing":0,"unpaired":0}
plain=next(iter(new.values()))
s=prompt(ex[0])
info.update(exMarker="[예시]" in s,plainMarker="[예시]" in prompt(plain),before=0<=s.find("[예시]")<s.find("[고정된 선언]"))
for x in ex:
 lines=[l.split("\t") for l in (Path("coding-tasks-v2")/x["taskId"]/"cases.tsv").read_text().splitlines() if l.strip()]
 assert all(len(row)==4 for row in lines)
 t=prompt(x)
 info["hidden"]+=any(row[0] in t for row in lines if row[1]!="public")
for k,x in old.items():
 y=new[k]
 info["status"]+=x["status"]==y["status"]
 u,v=x.get("outcomes",[]),y.get("outcomes",[])
 info["outcomes"]+=u==v
 info["unpaired"]+=abs(len(u)-len(v))
 for i in range(1,min(len(u),len(v))+1):
  p,q=[loc(d,z)/f"attempt-{i}"/"raw-response.txt" for d,z in [(a,x),(b,y)]]
  if p.is_file() and q.is_file():
   info["same" if hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(q.read_bytes()).digest() else "diff"]+=1
  else:info["missing"]+=1
print(json.dumps(info))
~~~

### 본 측정

nohup으로 실행한 Bash 명령입니다. 모델별 종료 코드 0과 150줄을 확인했습니다.

~~~bash
set -eo pipefail
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"; export PATH="$JAVA_HOME/bin:$PATH"; export PYTHONDONTWRITEBYTECODE=1; export VERIFY_IMAGE_NAME=olca-rerun-verifier:local;
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
test -n "$CP"
test ! -e experiments/public-examples/qwen2.5-3b
echo BEGIN 1 "$(date -Is)"
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models qwen2.5:3b --evidence off --self-check ex-select3 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/public-examples/qwen2.5-3b
echo FINISH 1 "$(date -Is)"
wc -l experiments/public-examples/qwen2.5-3b/runs.jsonl
test "$(wc -l < experiments/public-examples/qwen2.5-3b/runs.jsonl)" = 150
test ! -e experiments/public-examples/gemma2-2b
echo BEGIN 2 "$(date -Is)"
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models gemma2:2b --evidence off --self-check ex-select3 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/public-examples/gemma2-2b
echo FINISH 2 "$(date -Is)"
wc -l experiments/public-examples/gemma2-2b/runs.jsonl
test "$(wc -l < experiments/public-examples/gemma2-2b/runs.jsonl)" = 150
test ! -e experiments/public-examples/llama3.2-3b
echo BEGIN 3 "$(date -Is)"
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models llama3.2:3b --evidence off --self-check ex-select3 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/public-examples/llama3.2-3b
echo FINISH 3 "$(date -Is)"
wc -l experiments/public-examples/llama3.2-3b/runs.jsonl
test "$(wc -l < experiments/public-examples/llama3.2-3b/runs.jsonl)" = 150
~~~

### 집계 및 전송

~~~bash
set -eo pipefail
OLD="experiments/reason-first/qwen2.5-3b experiments/reason-first/gemma2-2b experiments/reason-first/llama3.2-3b"
NEW="experiments/public-examples/qwen2.5-3b experiments/public-examples/gemma2-2b experiments/public-examples/llama3.2-3b"
/usr/bin/python3.12 ml/run.py analysis.select_flow_report --runs $OLD $NEW --out experiments/public-examples/report | wc -l
/usr/bin/python3.12 ml/run.py analysis.unsolved_tasks --runs $NEW --flow ex-select3 --out experiments/public-examples/unsolved | wc -l
/usr/bin/python3.12 ml/run.py analysis.blocked_reasons --runs $NEW --flow ex-select3 --out experiments/public-examples/blocked | wc -l
/usr/bin/python3.12 ml/run.py analysis.time_breakdown --runs $NEW --out experiments/public-examples/time | wc -l
git rev-parse HEAD
git status -sb -uno
~~~

노트북에서 다음 파일만 tar 표준 출력으로 전송했습니다. Windows에서는 메모리에서 읽어 게시 사본을 생성했습니다.

~~~sh
tar cf - experiments/public-examples/smoke/conditions.json experiments/public-examples/smoke/summary.md experiments/public-examples/smoke/summary.json experiments/public-examples/smoke/runs.jsonl experiments/public-examples/qwen2.5-3b/conditions.json experiments/public-examples/qwen2.5-3b/summary.md experiments/public-examples/qwen2.5-3b/summary.json experiments/public-examples/qwen2.5-3b/runs.jsonl experiments/public-examples/gemma2-2b/conditions.json experiments/public-examples/gemma2-2b/summary.md experiments/public-examples/gemma2-2b/summary.json experiments/public-examples/gemma2-2b/runs.jsonl experiments/public-examples/llama3.2-3b/conditions.json experiments/public-examples/llama3.2-3b/summary.md experiments/public-examples/llama3.2-3b/summary.json experiments/public-examples/llama3.2-3b/runs.jsonl experiments/public-examples/smoke-report/select-flow.json experiments/public-examples/smoke-report/select-flow.md experiments/public-examples/report/select-flow.json experiments/public-examples/report/select-flow.md experiments/public-examples/unsolved/unsolved.json experiments/public-examples/unsolved/unsolved.md experiments/public-examples/blocked/blocked.json experiments/public-examples/blocked/blocked.md experiments/public-examples/time/time.json experiments/public-examples/time/time.md
~~~

### Windows 원격 변경 반영

~~~text
g fetch origin claude/pensive-mendel-wqjv1v
g merge --ff-only --no-overwrite-ignore 82c75f78eebfc99e7cd1c6ec181e8373294767fb
g status -sb
~~~

## Claude의 해석

위 내용은 Codex의 보고이고, 아래는 제가 이 커밋에 올라온 집계 파일(`experiments/public-examples/report`, `unsolved`, `blocked`, `time`)을 읽고 쓴 것입니다. 실행 기록 원본과 응답 원문은 보지 못했습니다. 2절의 관문 확인(a~e)은 Codex의 대조에 의존합니다.

### 관문

통과입니다. 새 흐름은 18/18회 켜졌고, 요청에 비공개 사례 이름이 들어간 실행은 0회였습니다. 새 커밋으로 다시 돌린 `select3`의 응답 36개가 이전 기록과 모두 같았으므로(SHA-256), 기준 쪽을 다시 돌리지 않고 `experiments/reason-first`의 `select3`을 쓴 것은 타당합니다.

### 공개 사례를 처음부터 보여 준 효과: 최종 통과는 기준 안쪽

사전에 정한 기준(`docs/public-examples.md`): 시드 평균 통과 수가 8 넘게 차이 나야 차이로 봅니다.

| 모델 | `select3` | `ex-select3` | 차이 | 기준(±8) |
|---|---:|---:|---:|---|
| qwen2.5:3b | 39.67 (41, 39, 39) | 38.33 (37, 36, 42) | −1.33 | 안쪽 |
| gemma2:2b | 32.0 (33, 30, 33) | 29.67 (33, 26, 30) | −2.33 | 안쪽 |
| llama3.2:3b | 29.0 (29, 32, 26) | 33.33 (35, 33, 32) | +4.33 | 안쪽 |

출처: `report/select-flow.md` "흐름별". **세 모델 모두 차이를 말할 수 없습니다.** "목표(기대값)를 모르는 채로 답을 쓰게 한 것이 틀린 답의 원인"이라는 추측은 이 측정에서 지지되지 않았습니다.

같은 과제·시드끼리 보면 한쪽만 통과한 짝이 양쪽에 다 있습니다(qwen2.5:3b 15 대 19, gemma2:2b 15 대 22, llama3.2:3b 33 대 20). 푸는 과제가 바뀔 뿐 수는 비슷합니다. Java와 Python은 같은 문제를 공유하므로 이 수로 새 유의확률을 만들지 않습니다.

### 예시에 맞춰 쓴 답(과접합)은 늘지 않았습니다

걱정했던 것은 예시를 보여 주면 모델이 예시에만 맞는 답을 쓰는 것이었습니다.

| 모델 | "냈지만 비공개 실패" `select3` → `ex-select3` |
|---|---|
| qwen2.5:3b | 0 → 1 |
| gemma2:2b | 7 → 4 |
| llama3.2:3b | 3 → 2 |

출처: 같은 표. 공개 사례는 다 맞고 숨겨 둔 사례에서 떨어진 실행은 늘지 않았습니다. 예시를 보여 줘도 예시에만 맞추는 답이 늘지 않았다는 뜻입니다. 다만 이것은 "과접합이 없다"가 아니라 "이 변경으로 늘지 않았다"까지입니다. gemma2:2b는 예시가 없을 때도 이런 실행이 7회 있었습니다.

### 기준 밖에서 눈에 띄는 것 (결론이 아니라 관찰)

| 관찰 | qwen2.5:3b | gemma2:2b | llama3.2:3b | 출처 |
|---|---|---|---|---|
| 1번째 답 통과 (150회 중) | 75 → 78 | 65 → 64 | 46 → 57 | "흐름별" |
| 형식 오류가 난 답 | 51 → 10 | 8 → 1 | 25 → 23 | "응답 쪽 기록" |
| 규칙 위반으로 끝난 실행 | 7 → 15 | 5 → 7 | 25 → 15 | "흐름별"의 상태별 수 |
| 못 푼 칸 (3시드 모두 실패) | 3 → 4 | 10 → 13 | 9 → 6 | `reason-first/unsolved-select3`, `public-examples/unsolved` |

- **qwen2.5:3b는 형식 오류가 줄었는데(51 → 10) 규칙 위반으로 끝난 실행이 늘었습니다(7 → 15).** 형식 오류는 다음 후보로 넘어가지만 규칙 위반은 실행을 즉시 끝내므로, 답이 형식을 통과하는 만큼 규칙 위반에 걸릴 기회도 늘어난 것으로 읽힙니다(추론이고 따로 확인하지 않았습니다). "말로 먼저" 흐름에서도 같은 모양이었습니다(형식 51 → 5, 규칙 위반 7 → 10).
- **llama3.2:3b는 좋아지는 방향입니다**(통과 +4.33, 1번째 답 46 → 57, 못 푼 칸 9 → 6, 세 시드 모두 `ex-select3` 쪽이 같거나 높음). 기준 안쪽이라 차이로 적지 않지만, "말로 먼저"에서 나빠지는 방향이었던 것과 반대입니다.
- **gemma2:2b는 나빠지는 방향입니다**(−2.33, 못 푼 칸 10 → 13 중 11칸이 "값이 틀림"). 예시를 봐도 값이 틀린 답을 냅니다.
- **세 모델이 모두 못 푼 과제가 하나 생겼습니다**: `java-most-frequent`. `select3`에서는 없었습니다.

### 세 번의 지시문 실험을 나란히

| 바꾼 것 | qwen2.5:3b | gemma2:2b | llama3.2:3b | 보고서 |
|---|---:|---:|---:|---|
| 풀이를 말로 먼저 (`plan-select3`) | +2.0 | +0.67 | −4.33 | `2026-12-13-reason-first.md` |
| 공개 사례를 처음부터 (`ex-select3`) | −1.33 | −2.33 | +4.33 | 이 문서 |

기준은 후보 3개 받기(`select3`)이고 값은 시드 평균 통과 수의 차이입니다. 여섯 칸 모두 ±8 안쪽이고 방향도 모델마다 다릅니다. 요청의 글을 바꾸는 것으로는 이 조건에서 통과 수가 움직이지 않았습니다.

### 판단

개발자가 정한 원칙(학습 부족이면 멈추고, 검사·프롬프트 부족이면 나아간다)에 비추면, 프롬프트 쪽 두 가지를 시험했고 둘 다 기준을 넘지 못했습니다. 남은 실패의 중심은 여전히 "값이 틀림"입니다. 이 과제 50개에서 요청의 글을 더 바꾸는 실험은 여기서 멈추는 것이 맞다고 봅니다. 다만 같은 50개로만 잰 결과이므로, 처음 보는 과제에서도 같은지는 확인하지 않았습니다.

### Codex가 지시와 다르게 한 것, 알려 온 것

- 노트북의 이전 측정 `runs.jsonl` 네 파일이 저장소에 올라온 사본과 해시가 달라(올릴 때 답안 줄 인용을 생략 표시로 바꿨기 때문), 병합할 때 노트북 원본을 덮지 않도록 제외 규칙을 임시로 썼다고 보고했습니다. 제가 프롬프트에서 예상하지 못한 부분입니다. 노트북 원본이 보존됐다는 것은 Codex의 보고이고 제가 확인하지 않았습니다.
- 측정 커밋은 `a23f581`입니다. 시범 화면 커밋(`82c75f7`)은 측정이 끝난 뒤 Windows에만 반영됐고 측정에는 들어가지 않았습니다.
- 올라온 `runs.jsonl`에서 답안 줄 인용 10건(컴파일 8, 형식 2)을 생략 표시로 바꿨습니다. 집계는 노트북 원본으로 돌았습니다.
