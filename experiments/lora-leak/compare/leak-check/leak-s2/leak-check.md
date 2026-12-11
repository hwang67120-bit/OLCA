# 1차 답안과 학습 예시 본문의 대조

- 학습 예시: `experiments/lora-aa/data`
- 평가 기록: `experiments/lora-leak/eval/leak-s2`
- 본문은 끝의 줄바꿈만 떼고 해시로 대조했습니다. 공백이나 이름이 조금만 달라도 다른 것으로 셉니다.

| 구분 | 실행 | 1차 통과 |
|---|---:|---:|
| 학습 예시와 같은 본문 | 24 | 24 |
| 다른 본문 | 25 | 24 |
| 본문 파일 없음(형식 오류 등) | 1 | - |
| 합계 | 50 | |

## 실행별

| 과제 | 모델 | 1차 결과 | 최종 상태 | 예시와 같음 | 그 과제의 예시 수 |
|---|---|---|---|---|---:|
| java-chunk-sums | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-collapse-runs | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-count-distinct | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-count-greater | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-dedupe-first-occurrence | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-evens-first | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-has-pair-sum | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-insert-position | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-is-palindrome | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 1 |
| java-is-sorted | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-local-peaks | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-longest-run | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-majority-value | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-max-adjacent-diff | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-most-frequent | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 2 |
| java-prefix-max | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| java-remove-value | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 2 |
| java-rotate-left | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-running-sum | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-second-largest | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| java-smallest-missing-positive | lora-leak-s2 | TESTS_FAILED | FAIL_AFTER_RETRY | 다름 | 1 |
| java-sum-evens | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-swap-pairs | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| java-two-sum-indices | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| java-unique-only | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-chunk-sums | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-collapse-runs | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-count-distinct | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-count-greater | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-dedupe-first-occurrence | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-evens-first | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-has-pair-sum | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 2 |
| python-insert-position | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-is-palindrome | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-is-sorted | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-local-peaks | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-longest-run | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-majority-value | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 2 |
| python-max-adjacent-diff | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 2 |
| python-most-frequent | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 2 |
| python-prefix-max | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-remove-value | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-rotate-left | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-running-sum | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-second-largest | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 3 |
| python-smallest-missing-positive | lora-leak-s2 | FORMAT_ERROR | FAIL_AFTER_RETRY | 본문 없음 | 2 |
| python-sum-evens | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 3 |
| python-swap-pairs | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| python-two-sum-indices | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 다름 | 1 |
| python-unique-only | lora-leak-s2 | PASSED | PASS_FIRST_TRY | 같음 | 2 |
