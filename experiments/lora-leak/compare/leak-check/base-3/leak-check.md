# 1차 답안과 학습 예시 본문의 대조

- 학습 예시: `experiments/lora-aa/data`
- 평가 기록: `experiments/lora-leak/eval/base-3`
- 본문은 끝의 줄바꿈만 떼고 해시로 대조했습니다. 공백이나 이름이 조금만 달라도 다른 것으로 셉니다.

| 구분 | 실행 | 1차 통과 |
|---|---:|---:|
| 학습 예시와 같은 본문 | 3 | 3 |
| 다른 본문 | 45 | 33 |
| 본문 파일 없음(형식 오류 등) | 2 | - |
| 합계 | 50 | |

## 실행별

| 과제 | 모델 | 1차 결과 | 최종 상태 | 예시와 같음 | 그 과제의 예시 수 |
|---|---|---|---|---|---:|
| java-chunk-sums | base | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-collapse-runs | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| java-count-distinct | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-count-greater | base | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-dedupe-first-occurrence | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-evens-first | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-has-pair-sum | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-insert-position | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| java-is-palindrome | base | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| java-is-sorted | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-local-peaks | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-longest-run | base | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-majority-value | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-max-adjacent-diff | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| java-most-frequent | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| java-prefix-max | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-remove-value | base | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-rotate-left | base | RULE_VIOLATION | RULE_VIOLATION | 다름 | 2 |
| java-running-sum | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-second-largest | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 1 |
| java-smallest-missing-positive | base | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| java-sum-evens | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-swap-pairs | base | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-two-sum-indices | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-unique-only | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-chunk-sums | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-collapse-runs | base | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-count-distinct | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-count-greater | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-dedupe-first-occurrence | base | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-evens-first | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-has-pair-sum | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| python-insert-position | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-is-palindrome | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-is-sorted | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-local-peaks | base | FORMAT_ERROR | PASS_AFTER_FIX | 본문 없음 | 3 |
| python-longest-run | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-majority-value | base | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| python-max-adjacent-diff | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| python-most-frequent | base | RULE_VIOLATION | RULE_VIOLATION | 다름 | 2 |
| python-prefix-max | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-remove-value | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-rotate-left | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| python-running-sum | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| python-second-largest | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-smallest-missing-positive | base | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| python-sum-evens | base | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-swap-pairs | base | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| python-two-sum-indices | base | FORMAT_ERROR | PASS_AFTER_FIX | 본문 없음 | 1 |
| python-unique-only | base | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
