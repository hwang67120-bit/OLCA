# 못 푼 과제가 막힌 곳

흐름 plan-select3, 근거 없는 판정된 실행 450회, 시드 201, 211, 221. 폴더는 읽기만 했습니다.

## 모델별 못 푼 칸

| 모델 | 못 푼 칸 | 값이 틀림 | 실행된 답 없음 | 섞임 |
|---|---:|---:|---:|---:|
| gemma2:2b | 11 | 11 | 0 | 0 |
| llama3.2:3b | 13 | 5 | 1 | 7 |
| qwen2.5:3b | 2 | 0 | 1 | 1 |

모든 모델이 못 푼 과제: 없음

- "못 푼 칸"은 한 모델이 한 과제를 모든 시드에서 통과하지 못한 경우입니다.
- "값이 틀림"은 그 칸의 모든 실행에서 답이 사례를 돌았고 기대값과 달랐다는 뜻입니다. 이유(풀이를 모름, 문제를 잘못 읽음)는 이 표로 알 수 없습니다.
- "실행된 답 없음"은 그 칸의 어느 답도 사례를 돌지 못해(형식·컴파일·연산 제한) 값이 맞는지 한 번도 확인되지 않았다는 뜻입니다.
- "섞임"은 사례를 돈 답이 있지만 규칙 위반이나 형식 문제로 끝난 실행도 있는 칸입니다.

## 못 푼 칸마다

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

- 틀린 공개 사례 수는 실행마다 하나씩 적고, 그 순서의 답이 사례를 돌지 못했으면 "-"입니다. 기록에는 1번째와 마지막 답의 수만 있습니다.

## 문제별 통과 (Java와 Python을 합침)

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

## 과제별 통과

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

- 칸은 통과한 실행 수 / 판정된 실행 수입니다. Java와 Python 과제는 같은 문제를 공유하므로 독립 표본으로 읽지 않습니다.
