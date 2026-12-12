# 온도별 대조

흐름 `off`, 근거 없는 실행만 셉니다. 폴더는 읽기만 했습니다.

## 폴더와 조건

| 이름 | 폴더 | 실행 | 온도 | 시드 | 서버 버전 | 과제 폴더 | 정책 판 | 커밋 |
|---|---|---:|---|---|---|---|---|---|
| t0 | `experiments/baseline-2026-12-11` | 200 | 0 | [101] | 0.40.21 | coding-tasks-v2 | 2 | bf71913 |
| t0.4 | `experiments/temperature/t04` | 600 | 0.4 | [101, 102, 103] | 0.40.21 | coding-tasks-v2 | 2 | 4a4521b |
| t0.8 | `experiments/temperature/t08` | 600 | 0.8 | [101, 102, 103] | 0.40.21 | coding-tasks-v2 | 2 | 4a4521b |

조건이 온도와 시드 말고도 다르면 아래 차이를 온도의 효과로만 읽을 수 없습니다.

## 모델별

| 모델 | 이름 | 시드 수 | 과제 | 1차 통과 평균 (범위) | 최종 통과 평균 (범위) | 늘 통과 | 가끔 통과 | 늘 실패 | 한 번이라도 통과 |
|---|---|---:|---:|---|---|---:|---:|---:|---:|
| qwen2.5 | t0 | 1 | 50 | 41.0 (41) | 45.0 (45) | 45 | 0 | 5 | 45 |
| qwen2.5 | t0.4 | 3 | 50 | 39.67 (39~40) | 43.67 (42~45) | 41 | 5 | 4 | 46 |
| qwen2.5 | t0.8 | 3 | 50 | 40.33 (37~44) | 44.67 (42~47) | 40 | 8 | 2 | 48 |
| qwen2.5:3b | t0 | 1 | 50 | 27.0 (27) | 29.0 (29) | 29 | 0 | 21 | 29 |
| qwen2.5:3b | t0.4 | 3 | 50 | 27.0 (23~29) | 30.0 (27~32) | 22 | 13 | 15 | 35 |
| qwen2.5:3b | t0.8 | 3 | 50 | 24.67 (20~31) | 27.0 (21~34) | 12 | 30 | 8 | 42 |
| llama3.2:3b | t0 | 1 | 50 | 24.0 (24) | 35.0 (35) | 35 | 0 | 15 | 35 |
| llama3.2:3b | t0.4 | 3 | 50 | 21.67 (16~27) | 28.67 (22~34) | 17 | 23 | 10 | 40 |
| llama3.2:3b | t0.8 | 3 | 50 | 16.33 (13~19) | 23.33 (16~28) | 10 | 26 | 14 | 36 |
| gemma2:2b | t0 | 1 | 50 | 27.0 (27) | 27.0 (27) | 27 | 0 | 23 | 27 |
| gemma2:2b | t0.4 | 3 | 50 | 24.33 (23~26) | 24.67 (23~26) | 15 | 19 | 16 | 34 |
| gemma2:2b | t0.8 | 3 | 50 | 25.0 (22~27) | 25.67 (24~27) | 14 | 24 | 12 | 38 |

- 평균과 범위는 시드별 통과 수(과제 수 기준)입니다. 시드가 하나면 범위는 그 값입니다.
- "가끔 통과"는 시드에 따라 통과와 실패가 갈린 과제입니다. 시드가 하나인 열에서는 늘 0입니다.

## 상태별 실행 수

| 모델 | 이름 | 상태별 수 | 1차 결과별 수 |
|---|---|---|---|
| qwen2.5 | t0 | FAIL_AFTER_RETRY 4, PASS_AFTER_FIX 4, PASS_FIRST_TRY 41, RULE_VIOLATION 1 | FORMAT_ERROR 4, PASSED 41, RULE_VIOLATION 1, TESTS_FAILED 4 |
| qwen2.5 | t0.4 | FAIL_AFTER_RETRY 14, PASS_AFTER_FIX 12, PASS_FIRST_TRY 119, RULE_VIOLATION 5 | COMPILE_ERROR 2, FORMAT_ERROR 11, PASSED 119, RULE_VIOLATION 4, TESTS_FAILED 14 |
| qwen2.5 | t0.8 | FAIL_AFTER_RETRY 11, PASS_AFTER_FIX 13, PASS_FIRST_TRY 121, RULE_VIOLATION 5 | COMPILE_ERROR 2, FORMAT_ERROR 11, PASSED 121, RULE_VIOLATION 5, TESTS_FAILED 11 |
| qwen2.5:3b | t0 | FAIL_AFTER_RETRY 20, PASS_AFTER_FIX 2, PASS_FIRST_TRY 27, RULE_VIOLATION 1 | COMPILE_ERROR 2, FORMAT_ERROR 5, PASSED 27, RULE_VIOLATION 1, TESTS_FAILED 15 |
| qwen2.5:3b | t0.4 | FAIL_AFTER_RETRY 57, PASS_AFTER_FIX 9, PASS_FIRST_TRY 81, RULE_VIOLATION 3 | COMPILE_ERROR 2, FORMAT_ERROR 20, PASSED 81, RULE_VIOLATION 3, TESTS_FAILED 43, TIMEOUT 1 |
| qwen2.5:3b | t0.8 | FAIL_AFTER_RETRY 63, PASS_AFTER_FIX 7, PASS_FIRST_TRY 74, RULE_VIOLATION 6 | COMPILE_ERROR 2, FORMAT_ERROR 27, PASSED 74, RULE_VIOLATION 5, TESTS_FAILED 42 |
| llama3.2:3b | t0 | FAIL_AFTER_RETRY 11, PASS_AFTER_FIX 11, PASS_FIRST_TRY 24, RULE_VIOLATION 4 | COMPILE_ERROR 5, FORMAT_ERROR 1, PASSED 24, RULE_VIOLATION 4, TESTS_FAILED 16 |
| llama3.2:3b | t0.4 | FAIL_AFTER_RETRY 57, PASS_AFTER_FIX 21, PASS_FIRST_TRY 65, RULE_VIOLATION 7 | COMPILE_ERROR 17, FORMAT_ERROR 11, PASSED 65, RULE_VIOLATION 5, TESTS_FAILED 52 |
| llama3.2:3b | t0.8 | FAIL_AFTER_RETRY 61, PASS_AFTER_FIX 21, PASS_FIRST_TRY 49, RULE_VIOLATION 19 | COMPILE_ERROR 17, FORMAT_ERROR 5, PASSED 49, RULE_VIOLATION 18, TESTS_FAILED 61 |
| gemma2:2b | t0 | FAIL_AFTER_RETRY 23, PASS_FIRST_TRY 27 | FORMAT_ERROR 1, PASSED 27, TESTS_FAILED 22 |
| gemma2:2b | t0.4 | FAIL_AFTER_RETRY 75, PASS_AFTER_FIX 1, PASS_FIRST_TRY 73, RULE_VIOLATION 1 | FORMAT_ERROR 4, PASSED 73, RULE_VIOLATION 1, TESTS_FAILED 72 |
| gemma2:2b | t0.8 | FAIL_AFTER_RETRY 71, PASS_AFTER_FIX 2, PASS_FIRST_TRY 75, RULE_VIOLATION 2 | COMPILE_ERROR 2, FORMAT_ERROR 6, PASSED 75, RULE_VIOLATION 1, TESTS_FAILED 66 |

## 첫 열과 견준 과제

- qwen2.5, t0 → t0.4: 늘 실패였다가 한 번이라도 통과 1개 (java-insert-position) / 늘 통과였다가 한 번이라도 실패 4개 (java-prefix-max, java-rotate-left, python-prefix-max, python-smallest-missing-positive)
- qwen2.5, t0 → t0.8: 늘 실패였다가 한 번이라도 통과 3개 (java-insert-position, java-longest-run, python-most-frequent) / 늘 통과였다가 한 번이라도 실패 6개 (java-is-palindrome, java-majority-value, java-rotate-left, java-sum-evens, python-prefix-max, python-smallest-missing-positive)
- qwen2.5:3b, t0 → t0.4: 늘 실패였다가 한 번이라도 통과 7개 (java-is-palindrome, java-most-frequent, java-second-largest, java-smallest-missing-positive, python-insert-position, python-is-palindrome, python-most-frequent) / 늘 통과였다가 한 번이라도 실패 10개 (java-count-greater, java-is-sorted, java-longest-run, python-chunk-sums, python-count-greater, python-evens-first, python-local-peaks, python-majority-value, python-running-sum, python-unique-only)
- qwen2.5:3b, t0 → t0.8: 늘 실패였다가 한 번이라도 통과 14개 (java-chunk-sums, java-is-palindrome, java-most-frequent, java-second-largest, java-smallest-missing-positive, java-swap-pairs, java-two-sum-indices, python-insert-position, python-is-palindrome, python-longest-run, python-max-adjacent-diff, python-most-frequent, python-second-largest, python-swap-pairs) / 늘 통과였다가 한 번이라도 실패 17개 (java-count-greater, java-dedupe-first-occurrence, java-evens-first, java-insert-position, java-is-sorted, java-longest-run, java-majority-value, java-sum-evens, java-unique-only, python-chunk-sums, python-collapse-runs, python-count-distinct, python-evens-first, python-local-peaks, python-majority-value, python-remove-value, python-running-sum)
- llama3.2:3b, t0 → t0.4: 늘 실패였다가 한 번이라도 통과 6개 (java-second-largest, java-smallest-missing-positive, python-chunk-sums, python-has-pair-sum, python-majority-value, python-swap-pairs) / 늘 통과였다가 한 번이라도 실패 21개 (java-count-greater, java-evens-first, java-has-pair-sum, java-insert-position, java-local-peaks, java-longest-run, java-majority-value, java-prefix-max, java-remove-value, java-running-sum, java-two-sum-indices, python-count-distinct, python-count-greater, python-evens-first, python-is-sorted, python-longest-run, python-max-adjacent-diff, python-remove-value, python-rotate-left, python-second-largest, python-smallest-missing-positive)
- llama3.2:3b, t0 → t0.8: 늘 실패였다가 한 번이라도 통과 4개 (java-is-palindrome, java-second-largest, java-smallest-missing-positive, python-has-pair-sum) / 늘 통과였다가 한 번이라도 실패 27개 (java-evens-first, java-insert-position, java-is-sorted, java-local-peaks, java-longest-run, java-majority-value, java-prefix-max, java-remove-value, java-rotate-left, java-running-sum, java-sum-evens, java-swap-pairs, java-two-sum-indices, python-collapse-runs, python-count-greater, python-evens-first, python-insert-position, python-is-palindrome, python-is-sorted, python-local-peaks, python-longest-run, python-max-adjacent-diff, python-prefix-max, python-remove-value, python-rotate-left, python-second-largest, python-smallest-missing-positive)
- gemma2:2b, t0 → t0.4: 늘 실패였다가 한 번이라도 통과 7개 (java-dedupe-first-occurrence, java-is-palindrome, java-local-peaks, java-running-sum, java-smallest-missing-positive, java-unique-only, python-majority-value) / 늘 통과였다가 한 번이라도 실패 12개 (java-chunk-sums, java-collapse-runs, java-majority-value, java-prefix-max, java-two-sum-indices, python-count-distinct, python-evens-first, python-longest-run, python-rotate-left, python-running-sum, python-second-largest, python-unique-only)
- gemma2:2b, t0 → t0.8: 늘 실패였다가 한 번이라도 통과 11개 (java-dedupe-first-occurrence, java-evens-first, java-is-palindrome, java-local-peaks, java-longest-run, java-remove-value, java-rotate-left, java-running-sum, java-smallest-missing-positive, java-unique-only, python-prefix-max) / 늘 통과였다가 한 번이라도 실패 14개 (java-chunk-sums, java-collapse-runs, java-has-pair-sum, java-prefix-max, java-two-sum-indices, python-chunk-sums, python-count-distinct, python-evens-first, python-insert-position, python-longest-run, python-rotate-left, python-running-sum, python-second-largest, python-unique-only)

## 시드에 따라 갈린 과제

| 모델 | 이름 | 과제 (통과한 시드 수/시드 수) |
|---|---|---|
| qwen2.5 | t0.4 | java-insert-position 1/3, java-prefix-max 2/3, java-rotate-left 2/3, python-prefix-max 1/3, python-smallest-missing-positive 2/3 |
| qwen2.5 | t0.8 | java-is-palindrome 2/3, java-longest-run 1/3, java-majority-value 2/3, java-rotate-left 2/3, java-sum-evens 2/3, python-most-frequent 1/3, python-prefix-max 2/3, python-smallest-missing-positive 2/3 |
| qwen2.5:3b | t0.4 | java-count-greater 2/3, java-is-palindrome 1/3, java-is-sorted 2/3, java-longest-run 2/3, java-second-largest 2/3, python-chunk-sums 2/3, python-count-greater 2/3, python-insert-position 1/3, python-is-palindrome 2/3, python-local-peaks 2/3, python-majority-value 2/3, python-running-sum 2/3, python-unique-only 2/3 |
| qwen2.5:3b | t0.8 | java-chunk-sums 2/3, java-count-greater 1/3, java-dedupe-first-occurrence 2/3, java-evens-first 2/3, java-insert-position 1/3, java-is-palindrome 2/3, java-is-sorted 2/3, java-longest-run 2/3, java-majority-value 2/3, java-most-frequent 1/3, java-second-largest 2/3, java-smallest-missing-positive 2/3, java-sum-evens 2/3, java-swap-pairs 1/3, java-two-sum-indices 1/3, java-unique-only 2/3, python-chunk-sums 2/3, python-collapse-runs 1/3, python-count-distinct 2/3, python-evens-first 1/3, python-insert-position 1/3, python-is-palindrome 1/3, python-local-peaks 1/3, python-longest-run 1/3, python-max-adjacent-diff 1/3, python-most-frequent 2/3, python-remove-value 2/3, python-running-sum 1/3, python-second-largest 1/3, python-swap-pairs 1/3 |
| llama3.2:3b | t0.4 | java-count-greater 2/3, java-evens-first 2/3, java-has-pair-sum 2/3, java-insert-position 1/3, java-local-peaks 2/3, java-longest-run 2/3, java-majority-value 1/3, java-prefix-max 1/3, java-remove-value 1/3, java-two-sum-indices 1/3, python-chunk-sums 1/3, python-count-distinct 2/3, python-count-greater 1/3, python-evens-first 2/3, python-has-pair-sum 2/3, python-is-sorted 1/3, python-longest-run 2/3, python-majority-value 1/3, python-max-adjacent-diff 1/3, python-remove-value 2/3, python-rotate-left 2/3, python-second-largest 2/3, python-smallest-missing-positive 1/3 |
| llama3.2:3b | t0.8 | java-evens-first 1/3, java-insert-position 1/3, java-is-palindrome 1/3, java-is-sorted 2/3, java-local-peaks 1/3, java-majority-value 1/3, java-prefix-max 1/3, java-remove-value 2/3, java-rotate-left 1/3, java-running-sum 2/3, java-second-largest 2/3, java-sum-evens 2/3, java-swap-pairs 1/3, java-two-sum-indices 2/3, python-collapse-runs 1/3, python-count-greater 2/3, python-evens-first 2/3, python-insert-position 2/3, python-is-palindrome 2/3, python-is-sorted 2/3, python-longest-run 1/3, python-max-adjacent-diff 2/3, python-prefix-max 1/3, python-remove-value 2/3, python-second-largest 1/3, python-smallest-missing-positive 2/3 |
| gemma2:2b | t0.4 | java-chunk-sums 2/3, java-collapse-runs 1/3, java-dedupe-first-occurrence 2/3, java-is-palindrome 1/3, java-local-peaks 2/3, java-majority-value 1/3, java-prefix-max 2/3, java-running-sum 2/3, java-smallest-missing-positive 1/3, java-two-sum-indices 2/3, java-unique-only 1/3, python-count-distinct 1/3, python-evens-first 2/3, python-longest-run 2/3, python-majority-value 1/3, python-rotate-left 1/3, python-running-sum 2/3, python-second-largest 1/3, python-unique-only 2/3 |
| gemma2:2b | t0.8 | java-chunk-sums 1/3, java-collapse-runs 1/3, java-dedupe-first-occurrence 1/3, java-evens-first 1/3, java-has-pair-sum 2/3, java-is-palindrome 1/3, java-longest-run 1/3, java-prefix-max 1/3, java-remove-value 1/3, java-rotate-left 1/3, java-running-sum 2/3, java-smallest-missing-positive 1/3, java-two-sum-indices 2/3, java-unique-only 1/3, python-chunk-sums 2/3, python-count-distinct 2/3, python-evens-first 2/3, python-insert-position 2/3, python-longest-run 2/3, python-prefix-max 1/3, python-rotate-left 2/3, python-running-sum 2/3, python-second-largest 2/3, python-unique-only 1/3 |
