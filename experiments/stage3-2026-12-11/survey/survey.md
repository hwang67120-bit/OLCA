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
