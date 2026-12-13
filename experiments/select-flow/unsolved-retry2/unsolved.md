# 못 푼 과제가 막힌 곳

흐름 retry2, 근거 없는 판정된 실행 450회, 시드 201, 211, 221. 폴더는 읽기만 했습니다.

## 모델별 못 푼 칸

| 모델 | 못 푼 칸 | 값이 틀림 | 실행 전에 막힘 | 섞임 |
|---|---:|---:|---:|---:|
| gemma2:2b | 16 | 14 | 0 | 2 |
| llama3.2:3b | 10 | 3 | 0 | 7 |
| qwen2.5:3b | 9 | 3 | 3 | 3 |

모든 모델이 못 푼 과제: java-most-frequent, java-rotate-left, python-swap-pairs

- "못 푼 칸"은 한 모델이 한 과제를 모든 시드에서 통과하지 못한 경우입니다.
- "값이 틀림"은 그 칸의 모든 실행에서 답이 사례를 돌았고 기대값과 달랐다는 뜻입니다. 이유(풀이를 모름, 문제를 잘못 읽음)는 이 표로 알 수 없습니다.
- "실행 전에 막힘"은 그 칸의 모든 실행이 형식·컴파일·연산 제한에서 끝나 답의 값이 맞는지 확인되지 않았다는 뜻입니다.

## 못 푼 칸마다

| 모델 | 과제 | 분류 | 실행이 끝난 모양 | 후보별 판정 (후보 수) | 1번째 답의 틀린 공개 사례 수 | 마지막 답의 틀린 공개 사례 수 | 같은 답을 다시 낸 실행 |
|---|---|---|---|---|---|---|---:|
| gemma2:2b | java-dedupe-first-occurrence | 섞임 | 사례 실패 2, 한 번도 실행 안 됨 1 | COMPILE_ERROR 3, TESTS_FAILED 6 (9) | 3, 3 | 3, 3 | 3 |
| gemma2:2b | java-evens-first | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 2, TESTS_FAILED 7 (9) | 3, 1, 5 | 3, 0, 5 | 2 |
| gemma2:2b | java-has-pair-sum | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 2, TESTS_FAILED 7 (9) | 2, 2, 1 | 2, 2, 0 | 2 |
| gemma2:2b | java-insert-position | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 3, 3, 3 | 3 |
| gemma2:2b | java-is-palindrome | 값이 틀림 | 공개만 통과 2, 사례 실패 1 | TESTS_FAILED 9 (9) | 0, 0, 0 | 2, 0, 0 | 3 |
| gemma2:2b | java-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | java-most-frequent | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 1, TESTS_FAILED 8 (9) | 0, 3, 3 | 3, 3, 3 | 3 |
| gemma2:2b | java-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 2, 3 | 2, 2, 3 | 3 |
| gemma2:2b | java-second-largest | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 3, 3, 3 | 3 |
| gemma2:2b | java-swap-pairs | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 5, 5 | 3, 5, 5 | 3 |
| gemma2:2b | java-two-sum-indices | 섞임 | 사례 실패 1, 연산 제한 위반 1, 한 번도 실행 안 됨 1 | FORMAT_ERROR 4, RULE_VIOLATION 1, TESTS_FAILED 2 (7) | 1 | 1 | 0 |
| gemma2:2b | python-local-peaks | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 9 (9) | 0, 0, 0 | 0, 0, 0 | 3 |
| gemma2:2b | python-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | python-prefix-max | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 4, 5, 3 | 4, 5, 3 | 3 |
| gemma2:2b | python-smallest-missing-positive | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 1, TESTS_FAILED 8 (9) | 2, 4, 4 | 2, 5, 4 | 2 |
| gemma2:2b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 5, 5, 0 | 5, 5, 4 | 3 |
| llama3.2:3b | java-majority-value | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 2, 4 | 3, 3, 4 | 1 |
| llama3.2:3b | java-most-frequent | 섞임 | 사례 실패 1, 연산 제한 위반 2 | COMPILE_ERROR 3, FORMAT_ERROR 1, RULE_VIOLATION 2, TESTS_FAILED 3 (9) | 1 | 1 | 0 |
| llama3.2:3b | java-rotate-left | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 2 | COMPILE_ERROR 2, FORMAT_ERROR 4, TESTS_FAILED 3 (9) | 2 | 2 | 1 |
| llama3.2:3b | java-unique-only | 섞임 | 사례 실패 2, 형식 위반 1 | FORMAT_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 5 (7) | 3, 0 | 3, 4 | 0 |
| llama3.2:3b | python-chunk-sums | 섞임 | 사례 실패 2, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 7 (8) | 4, 6, 6 | 4, 6, 0 | 0 |
| llama3.2:3b | python-dedupe-first-occurrence | 섞임 | 사례 실패 2, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 6 (7) | 6, 6 | 6, 6 | 0 |
| llama3.2:3b | python-has-pair-sum | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 6, 4, 4 | 6, 4, 4 | 1 |
| llama3.2:3b | python-insert-position | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 4, 6 | 2, 5, 6 | 1 |
| llama3.2:3b | python-swap-pairs | 섞임 | 사례 실패 1, 형식 위반 2 | RULE_VIOLATION 2, TESTS_FAILED 3 (5) | 3 | 3 | 0 |
| llama3.2:3b | python-two-sum-indices | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 1, 형식 위반 1 | FORMAT_ERROR 4, RULE_VIOLATION 1, TESTS_FAILED 2 (7) | 3 | 0 | 0 |
| qwen2.5:3b | java-collapse-runs | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 2 | FORMAT_ERROR 6, TESTS_FAILED 3 (9) | 3 | 3 | 1 |
| qwen2.5:3b | java-most-frequent | 섞임 | 사례 실패 2, 한 번도 실행 안 됨 1 | COMPILE_ERROR 4, TESTS_FAILED 5 (9) | 3, 3 | 0, 3 | 1 |
| qwen2.5:3b | java-rotate-left | 실행 전에 막힘 | 연산 제한 위반 1, 한 번도 실행 안 됨 2 | FORMAT_ERROR 6, RULE_VIOLATION 1 (7) | - | - | 0 |
| qwen2.5:3b | java-two-sum-indices | 실행 전에 막힘 | 한 번도 실행 안 됨 2, 형식 위반 1 | FORMAT_ERROR 7, RULE_VIOLATION 1, TESTS_FAILED 1 (9) | 3 | 0 | 0 |
| qwen2.5:3b | python-has-pair-sum | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 1, TESTS_FAILED 8 (9) | 1, 6, 6 | 1, 1, 6 | 2 |
| qwen2.5:3b | python-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 6 | 1, 1, 6 | 3 |
| qwen2.5:3b | python-second-largest | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 2 | FORMAT_ERROR 6, TESTS_FAILED 3 (9) | 6 | 6 | 0 |
| qwen2.5:3b | python-smallest-missing-positive | 실행 전에 막힘 | 한 번도 실행 안 됨 3 | FORMAT_ERROR 9 (9) | - | - | 0 |
| qwen2.5:3b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 4, 4, 3 | 3 |

- 틀린 공개 사례 수는 답이 한 번이라도 실행된 실행만 적습니다. 기록에는 1번째와 마지막 답의 수만 있습니다.

## 문제별 통과 (Java와 Python을 합침)

| 문제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| chunk-sums | 5/6 | 1/6 | 4/6 |
| collapse-runs | 4/6 | 3/6 | 2/6 |
| count-distinct | 5/6 | 3/6 | 6/6 |
| count-greater | 5/6 | 4/6 | 2/6 |
| dedupe-first-occurrence | 3/6 | 1/6 | 5/6 |
| evens-first | 1/6 | 2/6 | 2/6 |
| has-pair-sum | 3/6 | 2/6 | 3/6 |
| insert-position | 1/6 | 1/6 | 3/6 |
| is-palindrome | 1/6 | 5/6 | 5/6 |
| is-sorted | 5/6 | 5/6 | 6/6 |
| local-peaks | 1/6 | 2/6 | 6/6 |
| longest-run | 4/6 | 5/6 | 2/6 |
| majority-value | 4/6 | 1/6 | 2/6 |
| max-adjacent-diff | 0/6 | 3/6 | 4/6 |
| most-frequent | 3/6 | 1/6 | 2/6 |
| prefix-max | 2/6 | 5/6 | 5/6 |
| remove-value | 3/6 | 5/6 | 4/6 |
| rotate-left | 2/6 | 1/6 | 0/6 |
| running-sum | 2/6 | 3/6 | 4/6 |
| second-largest | 1/6 | 3/6 | 2/6 |
| smallest-missing-positive | 2/6 | 3/6 | 1/6 |
| sum-evens | 6/6 | 4/6 | 5/6 |
| swap-pairs | 0/6 | 1/6 | 1/6 |
| two-sum-indices | 1/6 | 1/6 | 1/6 |
| unique-only | 4/6 | 1/6 | 5/6 |

## 과제별 통과

| 과제 | gemma2:2b | llama3.2:3b | qwen2.5:3b |
|---|---:|---:|---:|
| java-chunk-sums | 2/3 | 1/3 | 1/3 |
| java-collapse-runs | 2/3 | 1/3 | 0/3 |
| java-count-distinct | 3/3 | 2/3 | 3/3 |
| java-count-greater | 2/3 | 3/3 | 1/3 |
| java-dedupe-first-occurrence | 0/3 | 1/3 | 2/3 |
| java-evens-first | 0/3 | 1/3 | 1/3 |
| java-has-pair-sum | 0/3 | 2/3 | 3/3 |
| java-insert-position | 0/3 | 1/3 | 2/3 |
| java-is-palindrome | 0/3 | 3/3 | 2/3 |
| java-is-sorted | 2/3 | 2/3 | 3/3 |
| java-local-peaks | 1/3 | 1/3 | 3/3 |
| java-longest-run | 2/3 | 3/3 | 1/3 |
| java-majority-value | 3/3 | 0/3 | 1/3 |
| java-max-adjacent-diff | 0/3 | 2/3 | 3/3 |
| java-most-frequent | 0/3 | 0/3 | 0/3 |
| java-prefix-max | 2/3 | 2/3 | 3/3 |
| java-remove-value | 2/3 | 3/3 | 1/3 |
| java-rotate-left | 0/3 | 0/3 | 0/3 |
| java-running-sum | 1/3 | 1/3 | 3/3 |
| java-second-largest | 0/3 | 1/3 | 2/3 |
| java-smallest-missing-positive | 2/3 | 2/3 | 1/3 |
| java-sum-evens | 3/3 | 1/3 | 3/3 |
| java-swap-pairs | 0/3 | 1/3 | 1/3 |
| java-two-sum-indices | 0/3 | 1/3 | 0/3 |
| java-unique-only | 1/3 | 0/3 | 3/3 |
| python-chunk-sums | 3/3 | 0/3 | 3/3 |
| python-collapse-runs | 2/3 | 2/3 | 2/3 |
| python-count-distinct | 2/3 | 1/3 | 3/3 |
| python-count-greater | 3/3 | 1/3 | 1/3 |
| python-dedupe-first-occurrence | 3/3 | 0/3 | 3/3 |
| python-evens-first | 1/3 | 1/3 | 1/3 |
| python-has-pair-sum | 3/3 | 0/3 | 0/3 |
| python-insert-position | 1/3 | 0/3 | 1/3 |
| python-is-palindrome | 1/3 | 2/3 | 3/3 |
| python-is-sorted | 3/3 | 3/3 | 3/3 |
| python-local-peaks | 0/3 | 1/3 | 3/3 |
| python-longest-run | 2/3 | 2/3 | 1/3 |
| python-majority-value | 1/3 | 1/3 | 1/3 |
| python-max-adjacent-diff | 0/3 | 1/3 | 1/3 |
| python-most-frequent | 3/3 | 1/3 | 2/3 |
| python-prefix-max | 0/3 | 3/3 | 2/3 |
| python-remove-value | 1/3 | 2/3 | 3/3 |
| python-rotate-left | 2/3 | 1/3 | 0/3 |
| python-running-sum | 1/3 | 2/3 | 1/3 |
| python-second-largest | 1/3 | 2/3 | 0/3 |
| python-smallest-missing-positive | 0/3 | 1/3 | 0/3 |
| python-sum-evens | 3/3 | 3/3 | 2/3 |
| python-swap-pairs | 0/3 | 0/3 | 0/3 |
| python-two-sum-indices | 1/3 | 0/3 | 1/3 |
| python-unique-only | 3/3 | 1/3 | 2/3 |

- 칸은 통과한 실행 수 / 판정된 실행 수입니다. Java와 Python 과제는 같은 문제를 공유하므로 독립 표본으로 읽지 않습니다.
