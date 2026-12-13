# 풀이 선행 흐름 · 판정 시간 확인과 본 측정

## 1. 실행 환경 및 시험

| 항목 | 기록 |
|---|---|
| 측정 커밋 | `cddce220085646e724bccc6b25f9178c81c74c59` |
| 브랜치 | `claude/pensive-mendel-wqjv1v` |
| Windows | `D:\Code\OLCA` · Ollama 0.40.22 · http://192.168.0.6:11434 |
| 노트북 | `/home/mycom/work/olca-rerun-h3WWDymx/code` · detached HEAD |
| 판정 | Docker · `olca-rerun-verifier:local` · 정책 2판 · coding-tasks-v2 |
| 시험 | 2026-12-13 18:25:58~18:26:09 KST |
| 확인 36회 | 2026-12-13 18:26:23~18:42:49 KST |
| 본 측정 900회 | 2026-12-13 18:43:19~2026-12-14 00:25:16 KST |
| 본 측정 집계 | 2026-12-14 00:25:34~00:25:37 KST |

Windows와 노트북 모두 측정 커밋으로 빨리 감기했습니다. 추적 파일 변경은 없었습니다. 모니터 브랜치를 병합하거나 모니터를 실행하지 않았습니다. 아래 경로는 별도 표시가 없으면 `experiments/reason-first/` 기준입니다.

| 모델 | Ollama digest |
|---|---|
| qwen2.5:3b | 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b |
| gemma2:2b | 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7 |
| llama3.2:3b | a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72 |

출처는 /api/version, /api/tags 및 각 폴더의 conditions.json입니다.

| 시험 | 전체 | 실패 | 오류 | 건너뜀 | 실행 결과 |
|---|---:|---:|---:|---:|---|
| PythonCodingRunnerTest | 12 | 0 | 0 | 0 | UP-TO-DATE |
| CodingRunCliTest | 14 | 0 | 0 | 0 | UP-TO-DATE |
| CodingRunnerTest | 50 | 0 | 0 | 1 | UP-TO-DATE |
| ml/tests | 81 | 0 | 0 | 0 | OK · 7.317초 |

Gradle은 BUILD SUCCESSFUL in 3s를 출력했습니다. test 태스크는 재실행하지 않았으며 시험 수는 build/test-results/test/TEST-*CodingRun*.xml에서 읽었습니다.

## 2. 확인 36회

| 항목 | 경로 또는 필드 | 결과 |
|---|---|---|
| a. 환경 확인 불가 | smoke2/runs.jsonl · ENV_UNVERIFIABLE | 0회 |
| a. 실행 오류 | smoke2/runs.jsonl · RUN_ERROR | 0회 |
| b. 검사기 캐시 | 이름에 policy-classes가 포함된 폴더 | 18개 |
| b. 검사기 클래스 | 캐시 안의 AnswerPolicy.class | 18곳 모두 있음 |
| b. 빌드 로그 | policy-build.log | 18건 모두 빈 파일 |
| c. Java 정책 검사 | run/policy.log | 25개 중 Unsupported answer operation 외의 비어 있지 않은 줄이 있는 판정 0건 |
| d. 최종 상태 | smoke 및 smoke2의 status | 36쌍 중 36쌍 일치 |
| d. 답별 판정 나열 | outcomes | 36쌍 중 36쌍 일치 |
| e. 동일 순번 응답 | raw-response.txt의 SHA-256 | 일치 74건, 다름 0건, 누락 0건, 순번 짝 없음 0건 |
| e. 동일 해시·다른 판정 | 모델·흐름·과제·순번 | 0건 |

모델·흐름·과제로 실행을 짝지었습니다. 두 확인의 시드는 201입니다. 응답 원문은 해시 대조에만 사용했습니다.

### f. 판정 하나에 드는 시간

smoke-time/time.md 및 smoke2-time/time.md의 ‘답안 컴파일·실행’ 열입니다.

| 모델 | 흐름 | 언어 | smoke (초) | smoke2 (초) |
|---|---|---|---:|---:|
| gemma2:2b | plan-select3 | java | 9.77 | 4.79 |
| gemma2:2b | plan-select3 | python | 1.41 | 1.39 |
| gemma2:2b | select3 | java | 8.97 | 4.71 |
| gemma2:2b | select3 | python | 1.8 | 1.41 |
| llama3.2:3b | plan-select3 | java | 7.46 | 4.52 |
| llama3.2:3b | plan-select3 | python | 1.42 | 1.4 |
| llama3.2:3b | select3 | java | 9.57 | 4.75 |
| llama3.2:3b | select3 | python | 1.48 | 1.44 |
| qwen2.5:3b | plan-select3 | java | 8.02 | 4.45 |
| qwen2.5:3b | plan-select3 | python | 1.42 | 1.41 |
| qwen2.5:3b | select3 | java | 9.71 | 4.78 |
| qwen2.5:3b | select3 | python | 1.42 | 1.38 |

## 3. 모델별 기록

시각은 KST이며 상태는 각 runs.jsonl의 status입니다. 줄 수는 wc -l로 확인했습니다.

| 폴더 | 시작 | 종료 | 줄 수 | PASS_FIRST_TRY | PASS_SELECTED | FAIL_AFTER_RETRY | RULE_VIOLATION | ENV_UNVERIFIABLE | RUN_ERROR |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| smoke2 | 12-13 18:26:23 | 12-13 18:42:49 | 36 | 10 | 6 | 16 | 4 | 0 | 0 |
| qwen2.5-3b | 12-13 18:43:19 | 12-13 20:25:11 | 300 | 165 | 79 | 39 | 17 | 0 | 0 |
| gemma2-2b | 12-13 20:25:11 | 12-13 22:25:57 | 300 | 138 | 56 | 101 | 5 | 0 | 0 |
| llama3.2-3b | 12-13 22:25:57 | 12-14 00:25:16 | 300 | 86 | 75 | 93 | 46 | 0 | 0 |

## 4. 본 측정 집계 표

### 흐름 대조

원본 `report/select-flow.md`

#### 흐름별

| 모델 | 흐름 | 실행 | 시드 | 최종 통과 평균 (시드별) | 1차 통과 | 통과한 시도 번호별 수 | 냈지만 비공개 실패 | 생성 중단된 후보 | 실행당 받은 답 평균 | 상태별 수 |
|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| gemma2:2b | select3 | 150 | 3 | 32.0 (33, 30, 33) | 65 | 1번째 65, 2번째 18, 3번째 13 | 7 | 0 | 1.88 | FAIL_AFTER_RETRY 49, PASS_FIRST_TRY 65, PASS_SELECTED 31, RULE_VIOLATION 5 |
| gemma2:2b | plan-select3 | 150 | 3 | 32.67 (32, 35, 31) | 73 | 1번째 73, 2번째 17, 3번째 8 | 6 | 0 | 1.84 | FAIL_AFTER_RETRY 52, PASS_FIRST_TRY 73, PASS_SELECTED 25 |
| llama3.2:3b | select3 | 150 | 3 | 29.0 (29, 32, 26) | 46 | 1번째 46, 2번째 29, 3번째 12 | 3 | 0 | 1.96 | FAIL_AFTER_RETRY 38, PASS_FIRST_TRY 46, PASS_SELECTED 41, RULE_VIOLATION 25 |
| llama3.2:3b | plan-select3 | 150 | 3 | 24.67 (22, 24, 28) | 40 | 1번째 40, 2번째 20, 3번째 14 | 2 | 0 | 2.09 | FAIL_AFTER_RETRY 55, PASS_FIRST_TRY 40, PASS_SELECTED 34, RULE_VIOLATION 21 |
| qwen2.5:3b | select3 | 150 | 3 | 39.67 (41, 39, 39) | 75 | 1번째 75, 2번째 26, 3번째 18 | 0 | 1 | 1.77 | FAIL_AFTER_RETRY 24, PASS_FIRST_TRY 75, PASS_SELECTED 44, RULE_VIOLATION 7 |
| qwen2.5:3b | plan-select3 | 150 | 3 | 41.67 (44, 41, 40) | 90 | 1번째 90, 2번째 23, 3번째 12 | 4 | 0 | 1.51 | FAIL_AFTER_RETRY 15, PASS_FIRST_TRY 90, PASS_SELECTED 35, RULE_VIOLATION 10 |

#### 같은 과제·시드끼리

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 통과 | A만 통과 (문제 수) | B만 통과 (문제 수) | 시드별 통과 A : B |
|---|---|---|---:|---:|---|---|---|
| gemma2:2b | plan-select3 | select3 | 150 | 81 | 17 (11) | 15 (9) | 201 → 32 : 33, 211 → 35 : 30, 221 → 31 : 33 |
| llama3.2:3b | plan-select3 | select3 | 150 | 48 | 26 (16) | 39 (18) | 201 → 22 : 29, 211 → 24 : 32, 221 → 28 : 26 |
| qwen2.5:3b | plan-select3 | select3 | 150 | 109 | 16 (11) | 10 (8) | 201 → 44 : 41, 211 → 41 : 39, 221 → 40 : 39 |

#### 1번째 답만 놓고 (같은 과제·시드끼리)

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 1차 통과 | A만 1차 통과 | B만 1차 통과 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | select3 | 150 | 48 | 25 | 17 |
| llama3.2:3b | plan-select3 | select3 | 150 | 12 | 28 | 34 |
| qwen2.5:3b | plan-select3 | select3 | 150 | 60 | 30 | 15 |

#### 응답 쪽 기록

| 모델 | 흐름 | 길이 제한에 잘린 응답 | 응답 하나의 평균 출력 토큰 | 형식 오류가 난 답 | 말로 먼저로 기록된 실행 |
|---|---|---:|---:|---:|---:|
| gemma2:2b | select3 | 0 | 102.2 | 8 | 0 |
| gemma2:2b | plan-select3 | 0 | 108.4 | 0 | 150 |
| llama3.2:3b | select3 | 1 | 92.3 | 25 | 0 |
| llama3.2:3b | plan-select3 | 10 | 169.7 | 28 | 150 |
| qwen2.5:3b | select3 | 0 | 88.3 | 51 | 0 |
| qwen2.5:3b | plan-select3 | 0 | 124.0 | 5 | 150 |

### select3 미통과 과제

원본 `unsolved-select3/unsolved.md`

#### 모델별 못 푼 칸

| 모델 | 못 푼 칸 | 값이 틀림 | 실행된 답 없음 | 섞임 |
|---|---:|---:|---:|---:|
| gemma2:2b | 10 | 9 | 0 | 1 |
| llama3.2:3b | 9 | 1 | 0 | 8 |
| qwen2.5:3b | 3 | 1 | 2 | 0 |

#### 못 푼 칸마다

| 모델 | 과제 | 분류 | 실행이 끝난 모양 | 후보별 판정 (후보 수) | 1번째 답의 틀린 공개 사례 수 | 마지막 답의 틀린 공개 사례 수 | 같은 답을 다시 낸 실행 |
|---|---|---|---|---|---|---|---:|
| gemma2:2b | java-evens-first | 섞임 | 사례 실패 2, 형식 위반 1 | FORMAT_ERROR 2, RULE_VIOLATION 1, TESTS_FAILED 6 (9) | 3, 1, 5 | -, 2, - | 0 |
| gemma2:2b | java-insert-position | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 3, 3, 3 | -, 3, 2 | 0 |
| gemma2:2b | java-is-palindrome | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 3 (3) | 0, 0, 0 | 0, 0, 0 | 0 |
| gemma2:2b | java-most-frequent | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, FORMAT_ERROR 1, TESTS_FAILED 7 (9) | -, 3, 3 | 3, -, 3 | 0 |
| gemma2:2b | java-second-largest | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 4, 5, 3 | 0 |
| gemma2:2b | java-swap-pairs | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 5, 5 | 5, 3, 4 | 1 |
| gemma2:2b | python-local-peaks | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 3 (3) | 0, 0, 0 | 0, 0, 0 | 0 |
| gemma2:2b | python-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | python-smallest-missing-positive | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 4, 4 | 3, 3, 3 | 1 |
| gemma2:2b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 5, 5, - | 4, 5, 5 | 0 |
| llama3.2:3b | java-majority-value | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 2, TESTS_FAILED 7 (9) | 3, 2, 4 | 2, 3, - | 0 |
| llama3.2:3b | java-most-frequent | 섞임 | 사례 실패 2, 연산 제한 위반 1 | COMPILE_ERROR 4, FORMAT_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 2 (8) | 1, -, - | -, -, - | 0 |
| llama3.2:3b | java-unique-only | 섞임 | 사례 실패 2, 형식 위반 1 | FORMAT_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 5 (7) | 3, -, - | 4, -, 3 | 0 |
| llama3.2:3b | python-chunk-sums | 섞임 | 공개만 통과 1, 사례 실패 1, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 8 (9) | 4, 6, 6 | -, 5, 0 | 0 |
| llama3.2:3b | python-dedupe-first-occurrence | 섞임 | 사례 실패 1, 연산 제한 위반 2 | FORMAT_ERROR 1, RULE_VIOLATION 2, TESTS_FAILED 3 (6) | -, 6, 6 | -, -, - | 0 |
| llama3.2:3b | python-majority-value | 섞임 | 사례 실패 2, 형식 위반 1 | COMPILE_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 5 (7) | -, 3, 3 | -, 4, 3 | 0 |
| llama3.2:3b | python-swap-pairs | 섞임 | 연산 제한 위반 1, 형식 위반 2 | RULE_VIOLATION 3, TESTS_FAILED 2 (5) | 3, -, - | -, -, - | 0 |
| llama3.2:3b | python-two-sum-indices | 섞임 | 공개만 통과 1, 사례 실패 1, 형식 위반 1 | FORMAT_ERROR 2, RULE_VIOLATION 1, TESTS_FAILED 3 (6) | -, -, 3 | -, -, 0 | 0 |
| llama3.2:3b | python-unique-only | 섞임 | 사례 실패 1, 연산 제한 위반 2 | RULE_VIOLATION 2, TESTS_FAILED 5 (7) | -, 3, 3 | -, -, 6 | 0 |
| qwen2.5:3b | java-rotate-left | 실행된 답 없음 | 연산 제한 위반 3 | FORMAT_ERROR 2, RULE_VIOLATION 3 (5) | -, -, - | -, -, - | 0 |
| qwen2.5:3b | python-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 6 | 1, 3, 3 | 1 |
| qwen2.5:3b | python-smallest-missing-positive | 실행된 답 없음 | 한 번도 실행 안 됨 3 | FORMAT_ERROR 9 (9) | -, -, - | -, -, - | 0 |

#### 문제별 통과 (Java와 Python을 합침)

| 문제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| chunk-sums | 6/6 | 1/6 | 6/6 |
| collapse-runs | 6/6 | 2/6 | 4/6 |
| count-distinct | 6/6 | 6/6 | 6/6 |
| count-greater | 5/6 | 3/6 | 5/6 |
| dedupe-first-occurrence | 4/6 | 2/6 | 6/6 |
| evens-first | 3/6 | 5/6 | 4/6 |
| has-pair-sum | 5/6 | 5/6 | 5/6 |
| insert-position | 3/6 | 4/6 | 4/6 |
| is-palindrome | 1/6 | 5/6 | 6/6 |
| is-sorted | 6/6 | 4/6 | 6/6 |
| local-peaks | 2/6 | 5/6 | 6/6 |
| longest-run | 6/6 | 5/6 | 5/6 |
| majority-value | 4/6 | 0/6 | 6/6 |
| max-adjacent-diff | 2/6 | 4/6 | 6/6 |
| most-frequent | 3/6 | 1/6 | 3/6 |
| prefix-max | 4/6 | 3/6 | 6/6 |
| remove-value | 5/6 | 6/6 | 5/6 |
| rotate-left | 3/6 | 3/6 | 0/6 |
| running-sum | 4/6 | 4/6 | 5/6 |
| second-largest | 2/6 | 5/6 | 3/6 |
| smallest-missing-positive | 3/6 | 4/6 | 3/6 |
| sum-evens | 6/6 | 4/6 | 5/6 |
| swap-pairs | 0/6 | 3/6 | 5/6 |
| two-sum-indices | 2/6 | 3/6 | 3/6 |
| unique-only | 5/6 | 0/6 | 6/6 |

#### 과제별 통과

| 과제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| java-chunk-sums | 3/3 | 1/3 | 3/3 |
| java-collapse-runs | 3/3 | 1/3 | 1/3 |
| java-count-distinct | 3/3 | 3/3 | 3/3 |
| java-count-greater | 2/3 | 2/3 | 2/3 |
| java-dedupe-first-occurrence | 1/3 | 2/3 | 3/3 |
| java-evens-first | 0/3 | 3/3 | 3/3 |
| java-has-pair-sum | 2/3 | 2/3 | 3/3 |
| java-insert-position | 0/3 | 2/3 | 2/3 |
| java-is-palindrome | 0/3 | 2/3 | 3/3 |
| java-is-sorted | 3/3 | 3/3 | 3/3 |
| java-local-peaks | 2/3 | 2/3 | 3/3 |
| java-longest-run | 3/3 | 3/3 | 2/3 |
| java-majority-value | 3/3 | 0/3 | 3/3 |
| java-max-adjacent-diff | 2/3 | 3/3 | 3/3 |
| java-most-frequent | 0/3 | 0/3 | 2/3 |
| java-prefix-max | 2/3 | 1/3 | 3/3 |
| java-remove-value | 2/3 | 3/3 | 2/3 |
| java-rotate-left | 1/3 | 2/3 | 0/3 |
| java-running-sum | 1/3 | 2/3 | 3/3 |
| java-second-largest | 0/3 | 3/3 | 2/3 |
| java-smallest-missing-positive | 3/3 | 3/3 | 3/3 |
| java-sum-evens | 3/3 | 2/3 | 3/3 |
| java-swap-pairs | 0/3 | 3/3 | 2/3 |
| java-two-sum-indices | 1/3 | 3/3 | 2/3 |
| java-unique-only | 2/3 | 0/3 | 3/3 |
| python-chunk-sums | 3/3 | 0/3 | 3/3 |
| python-collapse-runs | 3/3 | 1/3 | 3/3 |
| python-count-distinct | 3/3 | 3/3 | 3/3 |
| python-count-greater | 3/3 | 1/3 | 3/3 |
| python-dedupe-first-occurrence | 3/3 | 0/3 | 3/3 |
| python-evens-first | 3/3 | 2/3 | 1/3 |
| python-has-pair-sum | 3/3 | 3/3 | 2/3 |
| python-insert-position | 3/3 | 2/3 | 2/3 |
| python-is-palindrome | 1/3 | 3/3 | 3/3 |
| python-is-sorted | 3/3 | 1/3 | 3/3 |
| python-local-peaks | 0/3 | 3/3 | 3/3 |
| python-longest-run | 3/3 | 2/3 | 3/3 |
| python-majority-value | 1/3 | 0/3 | 3/3 |
| python-max-adjacent-diff | 0/3 | 1/3 | 3/3 |
| python-most-frequent | 3/3 | 1/3 | 1/3 |
| python-prefix-max | 2/3 | 2/3 | 3/3 |
| python-remove-value | 3/3 | 3/3 | 3/3 |
| python-rotate-left | 2/3 | 1/3 | 0/3 |
| python-running-sum | 3/3 | 2/3 | 2/3 |
| python-second-largest | 2/3 | 2/3 | 1/3 |
| python-smallest-missing-positive | 0/3 | 1/3 | 0/3 |
| python-sum-evens | 3/3 | 2/3 | 2/3 |
| python-swap-pairs | 0/3 | 0/3 | 3/3 |
| python-two-sum-indices | 1/3 | 0/3 | 1/3 |
| python-unique-only | 3/3 | 0/3 | 3/3 |

### plan-select3 미통과 과제

원본 `unsolved-plan/unsolved.md`

#### 모델별 못 푼 칸

| 모델 | 못 푼 칸 | 값이 틀림 | 실행된 답 없음 | 섞임 |
|---|---:|---:|---:|---:|
| gemma2:2b | 11 | 11 | 0 | 0 |
| llama3.2:3b | 13 | 5 | 1 | 7 |
| qwen2.5:3b | 2 | 0 | 1 | 1 |

#### 못 푼 칸마다

| 모델 | 과제 | 분류 | 실행이 끝난 모양 | 후보별 판정 (후보 수) | 1번째 답의 틀린 공개 사례 수 | 마지막 답의 틀린 공개 사례 수 | 같은 답을 다시 낸 실행 |
|---|---|---|---|---|---|---|---:|
| gemma2:2b | java-insert-position | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 4, 3, 3 | 0 |
| gemma2:2b | java-is-palindrome | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 4 (4) | 0, 3, 0 | 0, 0, 0 | 0 |
| gemma2:2b | java-most-frequent | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 3, 3, 3 | 0 |
| gemma2:2b | java-second-largest | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 4, 3, 3 | 4, 5, 5 | 0 |
| gemma2:2b | java-swap-pairs | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 3, 5, 3 | 0 |
| gemma2:2b | python-insert-position | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 2, 2 | 3, 2, 2 | 0 |
| gemma2:2b | python-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | python-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 1, 2 | 2, 1, 2 | 0 |
| gemma2:2b | python-running-sum | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 5, 5, 5 | 5, 5, 5 | 1 |
| gemma2:2b | python-smallest-missing-positive | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 4, 4 | 3, 4, 3 | 1 |
| gemma2:2b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | -, 5, 5 | 4, 5, 5 | 0 |
| llama3.2:3b | java-chunk-sums | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 1, 형식 위반 1 | COMPILE_ERROR 5, RULE_VIOLATION 1, TESTS_FAILED 1 (7) | 5, -, - | -, -, - | 0 |
| llama3.2:3b | java-is-palindrome | 값이 틀림 | 공개만 통과 1, 사례 실패 2 | COMPILE_ERROR 3, FORMAT_ERROR 1, TESTS_FAILED 3 (7) | 5, 0, 5 | -, 0, - | 0 |
| llama3.2:3b | java-most-frequent | 실행된 답 없음 | 연산 제한 위반 1, 한 번도 실행 안 됨 1, 형식 위반 1 | COMPILE_ERROR 3, RULE_VIOLATION 2 (5) | -, -, - | -, -, - | 0 |
| llama3.2:3b | java-prefix-max | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 3, FORMAT_ERROR 2, TESTS_FAILED 4 (9) | 4, 3, 4 | -, -, 3 | 0 |
| llama3.2:3b | java-rotate-left | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 1, 형식 위반 1 | COMPILE_ERROR 5, RULE_VIOLATION 1, TESTS_FAILED 1 (7) | -, -, - | -, -, - | 0 |
| llama3.2:3b | java-swap-pairs | 섞임 | 사례 실패 2, 연산 제한 위반 1 | COMPILE_ERROR 1, FORMAT_ERROR 3, RULE_VIOLATION 1, TESTS_FAILED 2 (7) | -, -, 4 | 5, -, - | 0 |
| llama3.2:3b | java-two-sum-indices | 값이 틀림 | 공개만 통과 1, 사례 실패 2 | COMPILE_ERROR 2, TESTS_FAILED 6 (8) | -, 3, 1 | 0, -, 1 | 0 |
| llama3.2:3b | python-dedupe-first-occurrence | 섞임 | 사례 실패 1, 연산 제한 위반 2 | RULE_VIOLATION 2, TESTS_FAILED 5 (7) | 6, 3, 6 | 6, -, - | 0 |
| llama3.2:3b | python-majority-value | 섞임 | 사례 실패 1, 연산 제한 위반 2 | RULE_VIOLATION 2, TESTS_FAILED 3 (5) | 1, -, - | 3, -, - | 0 |
| llama3.2:3b | python-most-frequent | 섞임 | 연산 제한 위반 3 | FORMAT_ERROR 1, RULE_VIOLATION 3, TESTS_FAILED 2 (6) | -, 6, 5 | -, -, - | 0 |
| llama3.2:3b | python-second-largest | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 5, 6, 5 | 5, 6, 5 | 0 |
| llama3.2:3b | python-two-sum-indices | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 3, 6, 3 | 6, 6, 6 | 0 |
| llama3.2:3b | python-unique-only | 섞임 | 사례 실패 2, 연산 제한 위반 1 | COMPILE_ERROR 1, FORMAT_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 5 (8) | 6, 6, 6 | 6, 3, - | 0 |
| qwen2.5:3b | java-rotate-left | 실행된 답 없음 | 연산 제한 위반 3 | RULE_VIOLATION 3 (3) | -, -, - | -, -, - | 0 |
| qwen2.5:3b | python-smallest-missing-positive | 섞임 | 공개만 통과 1, 사례 실패 1, 형식 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 7 (8) | 1, 5, 1 | 3, 0, - | 0 |

#### 문제별 통과 (Java와 Python을 합침)

| 문제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| chunk-sums | 6/6 | 3/6 | 5/6 |
| collapse-runs | 6/6 | 3/6 | 4/6 |
| count-distinct | 6/6 | 6/6 | 6/6 |
| count-greater | 6/6 | 6/6 | 5/6 |
| dedupe-first-occurrence | 5/6 | 2/6 | 5/6 |
| evens-first | 4/6 | 6/6 | 5/6 |
| has-pair-sum | 6/6 | 5/6 | 6/6 |
| insert-position | 0/6 | 4/6 | 5/6 |
| is-palindrome | 2/6 | 3/6 | 6/6 |
| is-sorted | 6/6 | 3/6 | 5/6 |
| local-peaks | 4/6 | 3/6 | 5/6 |
| longest-run | 6/6 | 4/6 | 6/6 |
| majority-value | 6/6 | 1/6 | 6/6 |
| max-adjacent-diff | 1/6 | 2/6 | 6/6 |
| most-frequent | 2/6 | 0/6 | 3/6 |
| prefix-max | 4/6 | 2/6 | 6/6 |
| remove-value | 6/6 | 5/6 | 5/6 |
| rotate-left | 1/6 | 2/6 | 3/6 |
| running-sum | 3/6 | 3/6 | 6/6 |
| second-largest | 1/6 | 1/6 | 4/6 |
| smallest-missing-positive | 1/6 | 4/6 | 3/6 |
| sum-evens | 6/6 | 4/6 | 6/6 |
| swap-pairs | 0/6 | 1/6 | 4/6 |
| two-sum-indices | 5/6 | 0/6 | 4/6 |
| unique-only | 5/6 | 1/6 | 6/6 |

#### 과제별 통과

| 과제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| java-chunk-sums | 3/3 | 0/3 | 2/3 |
| java-collapse-runs | 3/3 | 1/3 | 1/3 |
| java-count-distinct | 3/3 | 3/3 | 3/3 |
| java-count-greater | 3/3 | 3/3 | 2/3 |
| java-dedupe-first-occurrence | 2/3 | 2/3 | 2/3 |
| java-evens-first | 1/3 | 3/3 | 3/3 |
| java-has-pair-sum | 3/3 | 2/3 | 3/3 |
| java-insert-position | 0/3 | 2/3 | 2/3 |
| java-is-palindrome | 0/3 | 0/3 | 3/3 |
| java-is-sorted | 3/3 | 1/3 | 2/3 |
| java-local-peaks | 3/3 | 1/3 | 2/3 |
| java-longest-run | 3/3 | 2/3 | 3/3 |
| java-majority-value | 3/3 | 1/3 | 3/3 |
| java-max-adjacent-diff | 1/3 | 1/3 | 3/3 |
| java-most-frequent | 0/3 | 0/3 | 1/3 |
| java-prefix-max | 3/3 | 0/3 | 3/3 |
| java-remove-value | 3/3 | 2/3 | 2/3 |
| java-rotate-left | 1/3 | 0/3 | 0/3 |
| java-running-sum | 3/3 | 2/3 | 3/3 |
| java-second-largest | 0/3 | 1/3 | 2/3 |
| java-smallest-missing-positive | 1/3 | 2/3 | 3/3 |
| java-sum-evens | 3/3 | 2/3 | 3/3 |
| java-swap-pairs | 0/3 | 0/3 | 1/3 |
| java-two-sum-indices | 3/3 | 0/3 | 2/3 |
| java-unique-only | 2/3 | 1/3 | 3/3 |
| python-chunk-sums | 3/3 | 3/3 | 3/3 |
| python-collapse-runs | 3/3 | 2/3 | 3/3 |
| python-count-distinct | 3/3 | 3/3 | 3/3 |
| python-count-greater | 3/3 | 3/3 | 3/3 |
| python-dedupe-first-occurrence | 3/3 | 0/3 | 3/3 |
| python-evens-first | 3/3 | 3/3 | 2/3 |
| python-has-pair-sum | 3/3 | 3/3 | 3/3 |
| python-insert-position | 0/3 | 2/3 | 3/3 |
| python-is-palindrome | 2/3 | 3/3 | 3/3 |
| python-is-sorted | 3/3 | 2/3 | 3/3 |
| python-local-peaks | 1/3 | 2/3 | 3/3 |
| python-longest-run | 3/3 | 2/3 | 3/3 |
| python-majority-value | 3/3 | 0/3 | 3/3 |
| python-max-adjacent-diff | 0/3 | 1/3 | 3/3 |
| python-most-frequent | 2/3 | 0/3 | 2/3 |
| python-prefix-max | 1/3 | 2/3 | 3/3 |
| python-remove-value | 3/3 | 3/3 | 3/3 |
| python-rotate-left | 0/3 | 2/3 | 3/3 |
| python-running-sum | 0/3 | 1/3 | 3/3 |
| python-second-largest | 1/3 | 0/3 | 2/3 |
| python-smallest-missing-positive | 0/3 | 2/3 | 0/3 |
| python-sum-evens | 3/3 | 2/3 | 3/3 |
| python-swap-pairs | 0/3 | 1/3 | 3/3 |
| python-two-sum-indices | 2/3 | 0/3 | 2/3 |
| python-unique-only | 3/3 | 0/3 | 3/3 |

### select3 차단 사유

원본 `blocked-select3/blocked.md`

#### 모델·언어별

| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |
|---|---|---:|---:|---|
| gemma2:2b | java | 149 | 18 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 2, 규칙: 허용되지 않은 연산 2, 컴파일 오류 5, 형식: 본문 구간 밖을 다르게 보냄 3, 형식: 선언에서 지정자가 빠짐 5 |
| gemma2:2b | python | 133 | 1 | 컴파일 오류 1 |
| llama3.2:3b | java | 143 | 56 | 규칙: 고정 선언을 바꿈 2, 규칙: 메서드 범위를 닫고 코드를 추가 3, 규칙: 허용되지 않은 연산 1, 컴파일 오류 31, 형식: 선언에서 지정자가 빠짐 18, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python | 151 | 28 | 규칙: 고정 선언을 바꿈 5, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 규칙: 허용되지 않은 연산 13, 컴파일 오류 3, 형식: 본문 구간 밖을 다르게 보냄 5, 형식: 코드 블록이 닫히지 않음 1 |
| qwen2.5:3b | java | 119 | 27 | 규칙: 고정 선언을 바꿈 3, 규칙: 허용되지 않은 연산 4, 컴파일 오류 5, 형식: 본문 구간 밖을 다르게 보냄 8, 형식: 선언에서 지정자가 빠짐 7 |
| qwen2.5:3b | python | 147 | 37 | 모델 서버가 생성을 중단 1, 형식: 본문 구간 밖을 다르게 보냄 36 |

#### 막힌 연산의 이름

| 모델 | 언어 | 이름별 답 수 |
|---|---|---|
| gemma2:2b | java | `java/util/Comparator.naturalOrder` 1, `java/util/Map.values` 1 |
| llama3.2:3b | java | `java/util/Map.values` 1 |
| llama3.2:3b | python | `ImportFrom` 7, `indirect or unsupported call` 3, `_` 1, `next` 1, `pairwise` 1 |
| qwen2.5:3b | java | `java/util/Collections.rotate` 3, `java/lang/IllegalStateException` 1 |

#### 본문 구간 밖을 다르게 보낸 답

| 모델 | 언어 | 답 | 달랐던 자리별 수 |
|---|---|---:|---|
| gemma2:2b | java | 3 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 3 |
| llama3.2:3b | python | 5 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 1, 시작 표시 위쪽: 답안 파일에 없는 줄이 있음 4, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 1 |
| qwen2.5:3b | java | 8 | 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 8, 시작 표시 위쪽: 답안 파일에 없는 줄이 있음 3, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 5 |
| qwen2.5:3b | python | 36 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 1, 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 35, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 35 |

#### 규칙 위반으로 끝난 실행

| 모델 | 실행 | 받지 못한 후보 |
|---|---:|---:|
| gemma2:2b | 5 | 6 |
| llama3.2:3b | 25 | 33 |
| qwen2.5:3b | 7 | 8 |

#### 과제별 (사례를 돌지 못한 답이 있는 칸)

| 모델 | 과제 | 통과 / 실행 | 사유별 수 |
|---|---|---:|---|
| gemma2:2b | java-count-distinct | 3/3 | 컴파일 오류 1 |
| gemma2:2b | java-count-greater | 2/3 | 규칙: 허용되지 않은 연산 1 |
| gemma2:2b | java-dedupe-first-occurrence | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 3 |
| gemma2:2b | java-evens-first | 0/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 형식: 본문 구간 밖을 다르게 보냄 2 |
| gemma2:2b | java-insert-position | 0/3 | 컴파일 오류 1 |
| gemma2:2b | java-most-frequent | 0/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-prefix-max | 2/3 | 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-running-sum | 1/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| gemma2:2b | java-two-sum-indices | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 허용되지 않은 연산 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| gemma2:2b | java-unique-only | 2/3 | 컴파일 오류 1 |
| gemma2:2b | python-swap-pairs | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | java-chunk-sums | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 2 |
| llama3.2:3b | java-collapse-runs | 1/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 4, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-count-distinct | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-count-greater | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | java-dedupe-first-occurrence | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-evens-first | 3/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-has-pair-sum | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-insert-position | 2/3 | 컴파일 오류 3, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-is-sorted | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-local-peaks | 2/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-majority-value | 0/3 | 컴파일 오류 2 |
| llama3.2:3b | java-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 4, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-prefix-max | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 3 |
| llama3.2:3b | java-remove-value | 3/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-rotate-left | 2/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-running-sum | 2/3 | 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-second-largest | 3/3 | 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-sum-evens | 2/3 | 컴파일 오류 5 |
| llama3.2:3b | java-swap-pairs | 3/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-two-sum-indices | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-unique-only | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | python-chunk-sums | 0/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-collapse-runs | 1/3 | 규칙: 허용되지 않은 연산 2 |
| llama3.2:3b | python-count-greater | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-dedupe-first-occurrence | 0/3 | 규칙: 허용되지 않은 연산 2, 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-evens-first | 2/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-has-pair-sum | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-is-palindrome | 3/3 | 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-longest-run | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-majority-value | 0/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 1 |
| llama3.2:3b | python-most-frequent | 1/3 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 1 |
| llama3.2:3b | python-second-largest | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-smallest-missing-positive | 1/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | python-swap-pairs | 0/3 | 규칙: 고정 선언을 바꿈 2, 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-two-sum-indices | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 본문 구간 밖을 다르게 보냄 2 |
| llama3.2:3b | python-unique-only | 0/3 | 규칙: 허용되지 않은 연산 2 |
| qwen2.5:3b | java-chunk-sums | 3/3 | 컴파일 오류 2 |
| qwen2.5:3b | java-collapse-runs | 1/3 | 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | java-count-greater | 2/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 1 |
| qwen2.5:3b | java-dedupe-first-occurrence | 3/3 | 형식: 선언에서 지정자가 빠짐 1 |
| qwen2.5:3b | java-is-palindrome | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | java-longest-run | 2/3 | 규칙: 고정 선언을 바꿈 1, 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | java-majority-value | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | java-most-frequent | 2/3 | 컴파일 오류 1 |
| qwen2.5:3b | java-rotate-left | 0/3 | 규칙: 허용되지 않은 연산 3, 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | java-second-largest | 2/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1 |
| qwen2.5:3b | java-smallest-missing-positive | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | java-swap-pairs | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | java-two-sum-indices | 2/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | python-count-distinct | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-insert-position | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-longest-run | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 4 |
| qwen2.5:3b | python-majority-value | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-max-adjacent-diff | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 4 |
| qwen2.5:3b | python-most-frequent | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python-prefix-max | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 4 |
| qwen2.5:3b | python-running-sum | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-second-largest | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 5 |
| qwen2.5:3b | python-smallest-missing-positive | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 9 |
| qwen2.5:3b | python-sum-evens | 2/3 | 모델 서버가 생성을 중단 1, 형식: 본문 구간 밖을 다르게 보냄 2 |

### plan-select3 차단 사유

원본 `blocked-plan/blocked.md`

#### 모델·언어별

| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |
|---|---|---:|---:|---|
| gemma2:2b | java | 135 | 2 | 컴파일 오류 2 |
| gemma2:2b | python | 141 | 1 | 컴파일 오류 1 |
| llama3.2:3b | java | 156 | 81 | 규칙: 메서드 범위를 닫고 코드를 추가 5, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 3, 규칙: 허용되지 않은 연산 4, 컴파일 오류 46, 형식: 선언에서 지정자가 빠짐 21, 형식: 코드 블록이 닫히지 않음 2 |
| llama3.2:3b | python | 158 | 23 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 규칙: 허용되지 않은 연산 8, 컴파일 오류 9, 형식: 코드 블록이 닫히지 않음 5 |
| qwen2.5:3b | java | 126 | 29 | 규칙: 허용되지 않은 연산 8, 컴파일 오류 16, 형식: 본문 구간 밖을 다르게 보냄 2, 형식: 선언에서 지정자가 빠짐 3 |
| qwen2.5:3b | python | 101 | 4 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 규칙: 허용되지 않은 연산 1, 컴파일 오류 2 |

#### 막힌 연산의 이름

| 모델 | 언어 | 이름별 답 수 |
|---|---|---|
| llama3.2:3b | java | `Solution.swapPairs` 1, `java/util/Map$Entry.setValue` 1, `java/util/Optional.orElseThrow` 1, `java/util/stream/Stream.skip` 1 |
| llama3.2:3b | python | `ImportFrom` 7, `indirect or unsupported call` 1 |
| qwen2.5:3b | java | `java/util/Collections.rotate` 3, `java/util/ArrayDeque` 1, `java/util/List.forEach` 1, `java/util/List.removeIf` 1, `java/util/Map.values` 1, `java/util/stream/Stream.mapToInt` 1 |
| qwen2.5:3b | python | `_` 1 |

#### 본문 구간 밖을 다르게 보낸 답

| 모델 | 언어 | 답 | 달랐던 자리별 수 |
|---|---|---:|---|
| qwen2.5:3b | java | 2 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 1, 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 1, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 2 |

#### 규칙 위반으로 끝난 실행

| 모델 | 실행 | 받지 못한 후보 |
|---|---:|---:|
| llama3.2:3b | 21 | 33 |
| qwen2.5:3b | 10 | 15 |

#### 과제별 (사례를 돌지 못한 답이 있는 칸)

| 모델 | 과제 | 통과 / 실행 | 사유별 수 |
|---|---|---:|---|
| gemma2:2b | java-dedupe-first-occurrence | 2/3 | 컴파일 오류 1 |
| gemma2:2b | java-evens-first | 1/3 | 컴파일 오류 1 |
| gemma2:2b | python-swap-pairs | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | java-chunk-sums | 0/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 5 |
| llama3.2:3b | java-collapse-runs | 1/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 4 |
| llama3.2:3b | java-count-distinct | 3/3 | 컴파일 오류 4 |
| llama3.2:3b | java-count-greater | 3/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-dedupe-first-occurrence | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-evens-first | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-has-pair-sum | 2/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | java-insert-position | 2/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | java-is-palindrome | 0/3 | 컴파일 오류 3, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-is-sorted | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | java-local-peaks | 1/3 | 컴파일 오류 3, 형식: 선언에서 지정자가 빠짐 4 |
| llama3.2:3b | java-longest-run | 2/3 | 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-majority-value | 1/3 | 컴파일 오류 1 |
| llama3.2:3b | java-max-adjacent-diff | 1/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-most-frequent | 0/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 허용되지 않은 연산 1, 컴파일 오류 3 |
| llama3.2:3b | java-prefix-max | 0/3 | 컴파일 오류 3, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-remove-value | 2/3 | 형식: 선언에서 지정자가 빠짐 4 |
| llama3.2:3b | java-rotate-left | 0/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 5 |
| llama3.2:3b | java-running-sum | 2/3 | 컴파일 오류 3 |
| llama3.2:3b | java-second-largest | 1/3 | 규칙: 허용되지 않은 연산 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-smallest-missing-positive | 2/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | java-sum-evens | 2/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-swap-pairs | 0/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-two-sum-indices | 0/3 | 컴파일 오류 2 |
| llama3.2:3b | java-unique-only | 1/3 | 컴파일 오류 4 |
| llama3.2:3b | python-collapse-runs | 2/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | python-count-greater | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | python-dedupe-first-occurrence | 0/3 | 규칙: 허용되지 않은 연산 2 |
| llama3.2:3b | python-evens-first | 3/3 | 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-longest-run | 2/3 | 형식: 코드 블록이 닫히지 않음 2 |
| llama3.2:3b | python-majority-value | 0/3 | 규칙: 허용되지 않은 연산 2 |
| llama3.2:3b | python-max-adjacent-diff | 1/3 | 컴파일 오류 2 |
| llama3.2:3b | python-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 3, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-running-sum | 1/3 | 컴파일 오류 1 |
| llama3.2:3b | python-second-largest | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | python-smallest-missing-positive | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | python-sum-evens | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | python-two-sum-indices | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | python-unique-only | 0/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1, 형식: 코드 블록이 닫히지 않음 1 |
| qwen2.5:3b | java-chunk-sums | 2/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-collapse-runs | 1/3 | 형식: 선언에서 지정자가 빠짐 1 |
| qwen2.5:3b | java-count-distinct | 3/3 | 컴파일 오류 3 |
| qwen2.5:3b | java-count-greater | 2/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-dedupe-first-occurrence | 2/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-insert-position | 2/3 | 컴파일 오류 2 |
| qwen2.5:3b | java-is-palindrome | 3/3 | 컴파일 오류 2 |
| qwen2.5:3b | java-is-sorted | 2/3 | 컴파일 오류 5 |
| qwen2.5:3b | java-local-peaks | 2/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-longest-run | 3/3 | 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | java-most-frequent | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1 |
| qwen2.5:3b | java-rotate-left | 0/3 | 규칙: 허용되지 않은 연산 3 |
| qwen2.5:3b | java-second-largest | 2/3 | 컴파일 오류 1, 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | java-sum-evens | 3/3 | 컴파일 오류 2 |
| qwen2.5:3b | python-majority-value | 3/3 | 컴파일 오류 1 |
| qwen2.5:3b | python-running-sum | 3/3 | 컴파일 오류 1 |
| qwen2.5:3b | python-second-largest | 2/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | python-smallest-missing-positive | 0/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |

### 실행 시간

원본 `time/time.md`

#### 모델·흐름·언어별 합계

| 모델 | 흐름 | 언어 | 실행 | 받은 답 | 실행당 초 | 전체 초 | 모델 초 | 판정 초 | 나머지 초 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | java | 75 | 135 | 29.2 | 2190.2 | 675.7 | 1368.5 | 146.0 |
| gemma2:2b | plan-select3 | python | 75 | 141 | 19.1 | 1435.0 | 571.9 | 711.9 | 151.2 |
| gemma2:2b | select3 | java | 75 | 149 | 29.8 | 2232.9 | 713.0 | 1373.4 | 146.5 |
| gemma2:2b | select3 | python | 75 | 133 | 18.5 | 1386.6 | 538.8 | 699.3 | 148.5 |
| llama3.2:3b | plan-select3 | java | 75 | 156 | 28.6 | 2146.7 | 803.3 | 1201.9 | 141.4 |
| llama3.2:3b | plan-select3 | python | 75 | 158 | 21.8 | 1637.1 | 844.1 | 646.9 | 146.1 |
| llama3.2:3b | select3 | java | 75 | 143 | 26.5 | 1986.6 | 644.9 | 1200.5 | 141.2 |
| llama3.2:3b | select3 | python | 75 | 151 | 18.5 | 1388.3 | 653.5 | 589.6 | 145.3 |
| qwen2.5:3b | plan-select3 | java | 75 | 126 | 25.9 | 1941.3 | 578.4 | 1217.2 | 145.7 |
| qwen2.5:3b | plan-select3 | python | 75 | 101 | 14.8 | 1111.1 | 483.6 | 481.2 | 146.3 |
| qwen2.5:3b | select3 | java | 75 | 119 | 23.9 | 1790.9 | 556.4 | 1088.8 | 145.7 |
| qwen2.5:3b | select3 | python | 75 | 147 | 16.9 | 1269.3 | 597.3 | 526.0 | 146.0 |

#### 요청 하나에 드는 시간 (초)

| 모델 | 흐름 | 언어 | 요청 | 모델 내리기 | 요청~응답 | 그중 모델 올리기 | 그중 프롬프트 읽기 | 그중 답 생성 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | java | 135 | 1.35 | 3.66 | 2.08 | 0.15 | 1.38 |
| gemma2:2b | plan-select3 | python | 141 | 1.16 | 2.89 | 2.03 | 0.15 | 0.65 |
| gemma2:2b | select3 | java | 149 | 1.28 | 3.51 | 2.1 | 0.14 | 1.23 |
| gemma2:2b | select3 | python | 133 | 1.17 | 2.88 | 2.04 | 0.14 | 0.64 |
| llama3.2:3b | plan-select3 | java | 156 | 1.4 | 3.75 | 1.99 | 0.2 | 1.5 |
| llama3.2:3b | plan-select3 | python | 158 | 1.15 | 4.2 | 2.03 | 0.2 | 1.9 |
| llama3.2:3b | select3 | java | 143 | 1.36 | 3.15 | 1.99 | 0.18 | 0.91 |
| llama3.2:3b | select3 | python | 151 | 1.13 | 3.19 | 2.03 | 0.18 | 0.92 |
| qwen2.5:3b | plan-select3 | java | 126 | 1.22 | 3.37 | 1.99 | 0.21 | 1.13 |
| qwen2.5:3b | plan-select3 | python | 101 | 1.2 | 3.59 | 2.02 | 0.21 | 1.32 |
| qwen2.5:3b | select3 | java | 119 | 1.42 | 3.26 | 1.94 | 0.19 | 1.09 |
| qwen2.5:3b | select3 | python | 147 | 1.12 | 2.94 | 2.0 | 0.2 | 0.68 |

#### 판정 하나에 드는 시간 (초)

| 모델 | 흐름 | 언어 | 판정 | 이미지 확인·도구 버전 | 준비 | 답안 컴파일·실행 | 비교 |
|---|---|---|---:|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | java | 135 | 3.59 | 0.82 | 4.94 | 0.79 |
| gemma2:2b | plan-select3 | python | 141 | 1.42 | 0.9 | 1.82 | 0.91 |
| gemma2:2b | select3 | java | 138 | 3.56 | 0.78 | 4.88 | 0.74 |
| gemma2:2b | select3 | python | 133 | 1.6 | 1.1 | 1.71 | 0.86 |
| llama3.2:3b | plan-select3 | java | 125 | 3.41 | 0.85 | 4.88 | 0.47 |
| llama3.2:3b | plan-select3 | python | 152 | 1.14 | 0.84 | 1.56 | 0.72 |
| llama3.2:3b | select3 | java | 119 | 3.88 | 0.81 | 4.83 | 0.57 |
| llama3.2:3b | select3 | python | 139 | 1.17 | 0.81 | 1.55 | 0.71 |
| qwen2.5:3b | plan-select3 | java | 121 | 3.9 | 0.75 | 4.76 | 0.64 |
| qwen2.5:3b | plan-select3 | python | 100 | 1.69 | 0.82 | 1.53 | 0.77 |
| qwen2.5:3b | select3 | java | 101 | 4.49 | 0.77 | 4.82 | 0.7 |
| qwen2.5:3b | select3 | python | 110 | 1.48 | 0.82 | 1.68 | 0.81 |

## 5. 예상과 다른 점 및 미실행 항목

- Gradle 시험의 건너뜀 1건을 확인했습니다. 지정한 확인과 본 측정, 여섯 집계는 모두 종료 코드 0이었습니다. 측정 도중 중단하거나 재개한 실행은 없습니다.
- 노트북에서 가져온 30개 파일의 SHA-256은 전송 직후 모두 일치했습니다. 노트북 원본은 유지했습니다.
- runs.jsonl의 detail 일부에 컴파일러 또는 형식 검사가 인용한 답안 줄이 있었습니다. Windows 커밋 사본에서 컴파일 오류 상세는 생략 표시로 대체하고 형식 오류의 인용 부분도 생략했습니다. 다른 필드와 행 순서는 원본과 일치했습니다.

| 폴더 | 컴파일 오류 상세 생략 | 형식 오류 인용 생략 |
|---|---:|---:|
| smoke2 | 2 | 0 |
| qwen2.5-3b | 1 | 0 |
| gemma2-2b | 3 | 1 |
| llama3.2-3b | 21 | 2 |

## 6. 실행 명령

준비, 시험, 실행, 집계, 기록 대조 및 전송 명령의 종료 코드는 모두 0입니다. SSH 세션에서는 노트북 저장소 루트에서 지정한 환경 변수를 설정했습니다.

### Windows 및 번들

~~~powershell
git -c safe.directory=D:/Code/OLCA status --short
git -c safe.directory=D:/Code/OLCA rev-parse --abbrev-ref HEAD
git -c safe.directory=D:/Code/OLCA diff --stat
git -c safe.directory=D:/Code/OLCA status --porcelain --untracked-files=no
git -c safe.directory=D:/Code/OLCA fetch origin claude/pensive-mendel-wqjv1v
git -c safe.directory=D:/Code/OLCA merge --ff-only cddce22
git -c safe.directory=D:/Code/OLCA rev-parse HEAD
$src=Join-Path $env:TEMP 'olca-cddce22-y9k3jmk3f8.bundle'
git -c safe.directory=D:/Code/OLCA bundle create $src HEAD ^da7baab
scp -o BatchMode=yes -i $key $src "${target}:/tmp/olca-cddce22-y9k3jmk3f8.bundle"
~~~

브랜치 확인 결과는 claude/pensive-mendel-wqjv1v였습니다. diff --stat 출력은 비어 있었습니다. status --short 출력은 아래와 같습니다.

~~~text
?? .codex-attachments/
?? ollama-install.sh
~~~

### 노트북 준비 및 시험

~~~sh
set -eo pipefail
cd /home/mycom/work/olca-rerun-h3WWDymx/code
git fetch /tmp/olca-cddce22-y9k3jmk3f8.bundle HEAD
git diff --name-only --diff-filter=A HEAD FETCH_HEAD | while read -r f; do if [ -e "$f" ] || [ -L "$f" ]; then echo "$f"; test ! -L "$f"; test "$(git hash-object --no-filters "$f")" = "$(git rev-parse "FETCH_HEAD:$f")"; fi; done
git merge -q --ff-only FETCH_HEAD
git rev-parse HEAD
git status -sb -uno
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"; export PATH="$JAVA_HOME/bin:$PATH"; export PYTHONDONTWRITEBYTECODE=1; export VERIFY_IMAGE_NAME=olca-rerun-verifier:local;
./gradlew --offline test --tests '*CodingRun*'
/usr/bin/python3.12 -c 'from pathlib import Path; import xml.etree.ElementTree as E; print([(x.get("name"),x.get("tests"),x.get("failures"),x.get("errors"),x.get("skipped")) for x in [E.parse(f).getroot() for f in Path("build/test-results/test").glob("TEST-*CodingRun*.xml")]])'
/usr/bin/python3.12 -m unittest discover -s ml/tests -p "test_*.py" 2>&1 | tail -6
curl -fsS http://192.168.0.6:11434/api/version; echo; curl -fsS http://192.168.0.6:11434/api/tags | /usr/bin/python3.12 -c 'import json,sys; print({x["name"]:x["digest"] for x in json.load(sys.stdin)["models"] if x["name"] in ("qwen2.5:3b","gemma2:2b","llama3.2:3b")})'
~~~

### 확인 및 대조

~~~sh
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
test -n "$CP"
date -Is
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models qwen2.5:3b,gemma2:2b,llama3.2:3b --evidence off --self-check select3,plan-select3 --fresh-model --temperature 0.8 --seeds 201 --tasks python-smallest-missing-positive,java-rotate-left,python-rotate-left,java-is-palindrome,python-chunk-sums,java-count-distinct --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/reason-first/smoke2
date -Is
wc -l experiments/reason-first/smoke2/runs.jsonl
/usr/bin/python3.12 ml/run.py analysis.time_breakdown --runs experiments/reason-first/smoke2 --out experiments/reason-first/smoke2-time | wc -l
~~~

다음은 노트북에서 /usr/bin/python3.12 -c 로 실행한 읽기 전용 대조 명령의 인자입니다.

~~~python
from pathlib import Path
import hashlib,json
from collections import Counter
r=Path('experiments/reason-first')
a,b=r/'smoke',r/'smoke2'
def rows(d):
 rows=[json.loads(line) for line in (d/'runs.jsonl').read_text().splitlines()]
 pairs={(x['model'],x['selfCheck'],x['taskId']):x for x in rows}
 assert len(pairs)==len(rows)==36
 return pairs
old,new=rows(a),rows(b)
assert old.keys()==new.keys()
def root(d,x):return d/'coding-runs'/x['runId']
cache=[p for p in b.rglob('*policy-classes*') if p.is_dir()]
logs=list(b.rglob('policy-build.log'))
pol=[p for k,x in new.items() if k[2].startswith('java-') for p in root(b,x).glob('attempt-*/judge/run/policy.log')]
out={'states':dict(Counter(x['status'] for x in new.values())),'cache':len(cache),'class':sum((p/'AnswerPolicy.class').is_file() for p in cache),'build':len(logs),'lines':[p.open().readline().strip() for p in logs if p.stat().st_size],'pol':len(pol),'badpol':sum(any(l.strip() and 'Unsupported answer operation' not in l for l in p.read_text(errors='replace').splitlines()) for p in pol),'pairs':len(new),'status':0,'outcomes':0,'same':0,'diff':0,'missing':0,'unpaired':0,'bad':[]}
for k,y in new.items():
 x=old[k]
 out['status']+=x['status']==y['status']
 xo,yo=x.get('outcomes',[]),y.get('outcomes',[])
 out['outcomes']+=xo==yo
 out['unpaired']+=abs(len(xo)-len(yo))
 for i,(l,h) in enumerate(zip(xo,yo),1):
  p,q=[root(d,z)/('attempt-%d'%i)/'raw-response.txt' for d,z in [(a,x),(b,y)]]
  if not (p.is_file() and q.is_file()):
   out['missing']+=1
   continue
  if hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(q.read_bytes()).digest():
   out['same']+=1
   if l!=h:out['bad'].append([*k,i])
  else:out['diff']+=1
def times(d):
 t=(d/'time.md').read_text().split('## 판정 하나에 드는 시간')[1]
 return [list(map(str.strip,line.strip('|').split('|'))) for line in t.splitlines() if line.startswith('|')][2:]
out['times']=[times(r/d) for d in ['smoke-time','smoke2-time']]
print(json.dumps(out,ensure_ascii=False))
~~~

### 본 측정

nohup으로 실행한 Bash 명령의 순서입니다. 각 모델에서 종료 코드 0 및 300줄을 확인한 뒤 다음 모델로 넘어갔습니다.

~~~sh
set -eo pipefail
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
test -n "$CP"
echo BEGIN 1 "$(date -Is)"
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models qwen2.5:3b --evidence off --self-check select3,plan-select3 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/reason-first/qwen2.5-3b
echo FINISH 1 "$(date -Is)"
wc -l experiments/reason-first/qwen2.5-3b/runs.jsonl
test "$(wc -l < experiments/reason-first/qwen2.5-3b/runs.jsonl)" = 300
echo BEGIN 2 "$(date -Is)"
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models gemma2:2b --evidence off --self-check select3,plan-select3 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/reason-first/gemma2-2b
echo FINISH 2 "$(date -Is)"
wc -l experiments/reason-first/gemma2-2b/runs.jsonl
test "$(wc -l < experiments/reason-first/gemma2-2b/runs.jsonl)" = 300
echo BEGIN 3 "$(date -Is)"
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models llama3.2:3b --evidence off --self-check select3,plan-select3 --fresh-model --temperature 0.8 --seeds 201,211,221 --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/reason-first/llama3.2-3b
echo FINISH 3 "$(date -Is)"
wc -l experiments/reason-first/llama3.2-3b/runs.jsonl
test "$(wc -l < experiments/reason-first/llama3.2-3b/runs.jsonl)" = 300
~~~

### 본 측정 집계

~~~bash
set -eo pipefail
R="experiments/reason-first/qwen2.5-3b experiments/reason-first/gemma2-2b experiments/reason-first/llama3.2-3b"
/usr/bin/python3.12 ml/run.py analysis.select_flow_report --runs $R --out experiments/reason-first/report | wc -l
/usr/bin/python3.12 ml/run.py analysis.unsolved_tasks --runs $R --flow select3 --out experiments/reason-first/unsolved-select3 | wc -l
/usr/bin/python3.12 ml/run.py analysis.unsolved_tasks --runs $R --flow plan-select3 --out experiments/reason-first/unsolved-plan | wc -l
/usr/bin/python3.12 ml/run.py analysis.blocked_reasons --runs $R --flow select3 --out experiments/reason-first/blocked-select3 | wc -l
/usr/bin/python3.12 ml/run.py analysis.blocked_reasons --runs $R --flow plan-select3 --out experiments/reason-first/blocked-plan | wc -l
/usr/bin/python3.12 ml/run.py analysis.time_breakdown --runs $R --out experiments/reason-first/time | wc -l
~~~

### 결과 전송 및 검증

노트북 저장소 루트에서 아래 명령에 같은 30개 경로를 지정했습니다. Windows에서 tar 표준 출력을 메모리로 읽고 파일별 SHA-256을 대조했습니다.

~~~sh
tar cf - experiments/reason-first/smoke2/conditions.json experiments/reason-first/smoke2/summary.md experiments/reason-first/smoke2/summary.json experiments/reason-first/smoke2/runs.jsonl experiments/reason-first/qwen2.5-3b/conditions.json experiments/reason-first/qwen2.5-3b/summary.md experiments/reason-first/qwen2.5-3b/summary.json experiments/reason-first/qwen2.5-3b/runs.jsonl experiments/reason-first/gemma2-2b/conditions.json experiments/reason-first/gemma2-2b/summary.md experiments/reason-first/gemma2-2b/summary.json experiments/reason-first/gemma2-2b/runs.jsonl experiments/reason-first/llama3.2-3b/conditions.json experiments/reason-first/llama3.2-3b/summary.md experiments/reason-first/llama3.2-3b/summary.json experiments/reason-first/llama3.2-3b/runs.jsonl experiments/reason-first/smoke2-time/time.json experiments/reason-first/smoke2-time/time.md experiments/reason-first/report/select-flow.json experiments/reason-first/report/select-flow.md experiments/reason-first/unsolved-select3/unsolved.json experiments/reason-first/unsolved-select3/unsolved.md experiments/reason-first/unsolved-plan/unsolved.json experiments/reason-first/unsolved-plan/unsolved.md experiments/reason-first/blocked-select3/blocked.json experiments/reason-first/blocked-select3/blocked.md experiments/reason-first/blocked-plan/blocked.json experiments/reason-first/blocked-plan/blocked.md experiments/reason-first/time/time.json experiments/reason-first/time/time.md
sha256sum experiments/reason-first/smoke2/conditions.json experiments/reason-first/smoke2/summary.md experiments/reason-first/smoke2/summary.json experiments/reason-first/smoke2/runs.jsonl experiments/reason-first/qwen2.5-3b/conditions.json experiments/reason-first/qwen2.5-3b/summary.md experiments/reason-first/qwen2.5-3b/summary.json experiments/reason-first/qwen2.5-3b/runs.jsonl experiments/reason-first/gemma2-2b/conditions.json experiments/reason-first/gemma2-2b/summary.md experiments/reason-first/gemma2-2b/summary.json experiments/reason-first/gemma2-2b/runs.jsonl experiments/reason-first/llama3.2-3b/conditions.json experiments/reason-first/llama3.2-3b/summary.md experiments/reason-first/llama3.2-3b/summary.json experiments/reason-first/llama3.2-3b/runs.jsonl experiments/reason-first/smoke2-time/time.json experiments/reason-first/smoke2-time/time.md experiments/reason-first/report/select-flow.json experiments/reason-first/report/select-flow.md experiments/reason-first/unsolved-select3/unsolved.json experiments/reason-first/unsolved-select3/unsolved.md experiments/reason-first/unsolved-plan/unsolved.json experiments/reason-first/unsolved-plan/unsolved.md experiments/reason-first/blocked-select3/blocked.json experiments/reason-first/blocked-select3/blocked.md experiments/reason-first/blocked-plan/blocked.json experiments/reason-first/blocked-plan/blocked.md experiments/reason-first/time/time.json experiments/reason-first/time/time.md
~~~

## Claude의 해석

위 내용은 Codex의 보고이고, 아래는 제가 이 커밋에 올라온 집계 파일(`experiments/reason-first/report`, `unsolved-*`, `blocked-*`, `time`, `smoke2-time`)을 읽고 쓴 것입니다. 실행 기록 원본(`coding-runs`)과 응답 원문은 보지 못했습니다. 2절의 확인 항목(a~e)은 Codex의 대조에 의존합니다.

### 판정 속도 변경 (커밋 `cddce22`)

| 확인한 것 | 결과 | 출처 |
|---|---|---|
| 같은 응답에 판정이 달라졌는가 | 응답 74개가 모두 지난 관문과 같았고(SHA-256), 판정이 달라진 것은 0건 | 2절 e (Codex 대조) |
| 검사기 캐시가 동작했는가 | 캐시 폴더 18개 모두 클래스가 있고 빌드 로그는 비어 있음 | 2절 b (Codex 대조) |
| Java 답안의 컴파일·실행 단계 | 판정 하나에 7.5~9.8초 → 4.5~4.8초 | 2절 f (`smoke-time`, `smoke2-time`) |
| 900회 전체 | 341.9분, 실행당 22.8초. 지난 관문은 실행당 29.4초(36회 1,057초) | `time/time.md` |

판정 결과는 그대로이고 Java 판정이 절반 가까이로 줄었습니다. 전체로는 실행당 약 22% 줄었습니다(관문 6개 과제와 본 측정 50개 과제는 과제 구성이 달라 정확한 비교는 아닙니다). 지금 비중은 판정 54%, 모델 37%, 나머지 9%입니다.

### 다시 돌린 `select3`은 지난 측정과 같았습니다

이번 `select3` 450회의 집계가 지난 후보 선택 측정(`experiments/select-flow/report/select-flow.md`)과 모든 칸에서 같습니다: 시드별 통과 수(qwen2.5:3b 41·39·39, gemma2:2b 33·30·33, llama3.2:3b 29·32·26), 통과한 시도 번호별 수, 상태별 수, 사례를 돌지 못한 답의 수(64/266, 19/282, 84/294). 지난 측정의 `runs.jsonl`은 이 저장소에 없어 실행 하나하나를 짝지어 보지는 못했고, 집계가 같다는 것까지만 확인했습니다.

뜻: 같은 조건을 다시 돌려서 생기는 흔들림은 이 조건에서 집계에 나타나지 않습니다. 사전에 정한 기준 8은 "다시 돌리면 생기는 흔들림"보다는 훨씬 크고, 남는 불확실성은 시드와 과제가 달라질 때의 차이입니다.

### 풀이를 말로 먼저 쓰게 한 효과: 최종 통과는 기준 안쪽

사전에 정한 기준(`docs/reason-first.md`): 시드 평균 통과 수가 8 넘게 차이 나야 차이로 봅니다.

| 모델 | `select3` | `plan-select3` | 차이 | 기준(±8) |
|---|---:|---:|---:|---|
| qwen2.5:3b | 39.67 (41, 39, 39) | 41.67 (44, 41, 40) | +2.0 | 안쪽 |
| gemma2:2b | 32.0 (33, 30, 33) | 32.67 (32, 35, 31) | +0.67 | 안쪽 |
| llama3.2:3b | 29.0 (29, 32, 26) | 24.67 (22, 24, 28) | −4.33 | 안쪽 |

출처: `report/select-flow.md` "흐름별". **세 모델 모두 최종 통과에서는 차이를 말할 수 없습니다.** 나아졌다고도 나빠졌다고도 적지 않습니다.

같은 과제·시드끼리 보면 한쪽만 통과한 짝이 양쪽에 다 있습니다(qwen2.5:3b 16 대 10, gemma2:2b 17 대 15, llama3.2:3b 26 대 39). 푸는 과제가 바뀔 뿐 수는 비슷합니다. Java와 Python은 같은 문제를 공유하므로 이 수로 새 유의확률을 만들지 않습니다.

### 기준 밖에서 눈에 띄는 것 (결론이 아니라 관찰)

| 관찰 | qwen2.5:3b | gemma2:2b | llama3.2:3b | 출처 |
|---|---|---|---|---|
| 1번째 답 통과 (150회 중) | 75 → 90 | 65 → 73 | 46 → 40 | "흐름별" |
| 형식 오류가 난 답 | 51 → 5 | 8 → 0 | 25 → 28 | "응답 쪽 기록" |
| 응답 하나의 출력 토큰 | 88 → 124 | 102 → 108 | 92 → 170 | 같음 |
| 길이 제한에 잘린 응답 | 0 → 0 | 0 → 0 | 1 → 10 | 같음 |
| 컴파일 오류가 난 답 | 5 → 18 | 6 → 3 | 34 → 55 | `blocked-select3`, `blocked-plan` |
| 실행당 받은 답 | 1.77 → 1.51 | 1.88 → 1.84 | 1.96 → 2.09 | "흐름별" |
| 못 푼 칸 (3시드 모두 실패) | 3 → 2 | 10 → 11 | 9 → 13 | `unsolved-select3`, `unsolved-plan` |

- **qwen2.5:3b의 형식 문제가 거의 사라졌습니다.** "본문 구간 밖을 다르게 보냄"이 44개(Python 36, Java 8)에서 2개가 됐습니다. 답안 파일을 통째로 되돌려 보내던 버릇이, 말로 먼저 쓰고 코드 블록 하나에 담으라는 지시에서 줄었습니다. 그 결과 1번째 답 통과가 15개 늘고 받는 답 수가 줄었습니다. 그런데 최종 통과는 +2에 그칩니다. 후보를 3개까지 받는 흐름이 이미 형식 문제를 다음 후보로 넘겨 풀고 있었기 때문으로 읽힙니다(같은 흐름 안의 수치에서 추론한 것이고, 따로 확인하지 않았습니다).
- **대신 qwen2.5:3b의 Java 컴파일 오류가 5 → 16으로 늘었습니다.** 형식에서 걸리던 답 일부가 이제 컴파일에서 걸리는 것인지, 새로 생긴 문제인지는 이 집계로 알 수 없습니다.
- **llama3.2:3b에는 부담이 됐습니다.** 출력이 거의 두 배가 되고, 길이 제한에 잘린 응답이 10개, 컴파일 오류가 34 → 55입니다. 통과 수 차이(−4.33)는 기준 안쪽이지만 방향은 일관됩니다.
- **gemma2:2b는 거의 그대로입니다.** 못 푼 11칸이 모두 "값이 틀림"입니다. 답은 실행되는데 값이 틀리는 것이므로 형식이나 지시문의 문제가 아닙니다.

### 판단

사전 기준으로는 "풀이를 말로 먼저 쓰게 하는 지시는 최종 통과를 바꾸지 못했다"입니다. 개발자가 정한 원칙(학습 부족이면 멈추고, 검사·프롬프트 부족이면 나아간다)에 비추면:

- 형식 문제는 지시문으로 줄일 수 있는 문제였습니다(qwen2.5:3b 51 → 5). 다만 후보 선택이 이미 흡수하고 있어 통과 수로는 이어지지 않았습니다.
- 남은 실패의 중심은 "값이 틀림"(gemma2:2b 11칸 전부)과 컴파일 오류(llama3.2:3b)입니다. 지시문을 한 번 더 고쳐서 풀릴 종류라는 근거는 이번 측정에 없습니다.

어느 쪽으로 갈지는 개발자가 정합니다.

### Codex가 지시와 다르게 한 것

`runs.jsonl`의 `detail`에 컴파일러나 형식 검사가 인용한 답안 줄이 있어, Codex가 커밋 사본에서 그 부분을 생략 표시로 바꿨습니다(5절의 표: 합계 컴파일 27건, 형식 3건). 답안 본문을 올리지 않는다는 규칙에 맞는 처리이고, 제가 프롬프트에 적지 않았던 부분입니다. 노트북 원본은 그대로라고 보고됐습니다. 집계 도구는 노트북 원본으로 돌았으므로 집계 수치에는 영향이 없습니다.
