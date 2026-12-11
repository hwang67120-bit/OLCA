# 1차 답안과 학습 예시 본문의 대조

- 학습 예시: `experiments/lora-aa/data`
- 평가 기록: `experiments/lora-aa/eval/s1-1/fold-0`, `experiments/lora-aa/eval/s1-1/fold-1`, `experiments/lora-aa/eval/s1-1/fold-2`, `experiments/lora-aa/eval/s1-1/fold-3`, `experiments/lora-aa/eval/s1-1/fold-4`
- 본문은 끝의 줄바꿈만 떼고 해시로 대조했습니다. 공백이나 이름이 조금만 달라도 다른 것으로 셉니다.

| 구분 | 실행 | 1차 통과 |
|---|---:|---:|
| 학습 예시와 같은 본문 | 6 | 6 |
| 다른 본문 | 44 | 28 |
| 본문 파일 없음(형식 오류 등) | 0 | - |
| 합계 | 50 | |

## 실행별

| 과제 | 모델 | 1차 결과 | 최종 상태 | 예시와 같음 | 그 과제의 예시 수 |
|---|---|---|---|---|---:|
| java-chunk-sums | lora-fold2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-collapse-runs | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-count-distinct | lora-fold2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-count-greater | lora-fold0 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-dedupe-first-occurrence | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-evens-first | lora-fold0 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| java-has-pair-sum | lora-fold0 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-insert-position | lora-fold3 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| java-is-palindrome | lora-fold1 | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| java-is-sorted | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-local-peaks | lora-fold0 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-longest-run | lora-fold0 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-majority-value | lora-fold1 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-max-adjacent-diff | lora-fold2 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| java-most-frequent | lora-fold3 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| java-prefix-max | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-remove-value | lora-fold3 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-rotate-left | lora-fold1 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| java-running-sum | lora-fold3 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-second-largest | lora-fold2 | COMPILE_ERROR | FAIL_AFTER_RETRY | 다름 | 1 |
| java-smallest-missing-positive | lora-fold1 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 1 |
| java-sum-evens | lora-fold3 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-swap-pairs | lora-fold1 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| java-two-sum-indices | lora-fold4 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-unique-only | lora-fold2 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| python-chunk-sums | lora-fold2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-collapse-runs | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-count-distinct | lora-fold2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-count-greater | lora-fold0 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-dedupe-first-occurrence | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-evens-first | lora-fold0 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| python-has-pair-sum | lora-fold0 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| python-insert-position | lora-fold3 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-is-palindrome | lora-fold1 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-is-sorted | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-local-peaks | lora-fold0 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-longest-run | lora-fold0 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-majority-value | lora-fold1 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| python-max-adjacent-diff | lora-fold2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| python-most-frequent | lora-fold3 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| python-prefix-max | lora-fold4 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| python-remove-value | lora-fold3 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-rotate-left | lora-fold1 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 3 |
| python-running-sum | lora-fold3 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-second-largest | lora-fold2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-smallest-missing-positive | lora-fold1 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
| python-sum-evens | lora-fold3 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-swap-pairs | lora-fold1 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 1 |
| python-two-sum-indices | lora-fold4 | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| python-unique-only | lora-fold2 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 2 |
