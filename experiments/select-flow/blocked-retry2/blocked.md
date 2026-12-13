# 사례를 돌지 못한 답의 사유

흐름 retry2, 근거 없는 판정된 실행 450회. 폴더는 읽기만 했습니다. 시도 기록을 찾지 못한 실행 0회.

## 모델·언어별

| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |
|---|---|---:|---:|---|
| gemma2:2b | java | 167 | 19 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 7, 형식: 본문 구간 밖을 다르게 보냄 7, 형식: 선언에서 지정자가 빠짐 3 |
| gemma2:2b | python | 144 | 4 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | java | 159 | 83 | 규칙: 고정 선언을 바꿈 1, 규칙: 메서드 범위를 닫고 코드를 추가 3, 규칙: 허용되지 않은 연산 4, 컴파일 오류 57, 형식: 선언에서 지정자가 빠짐 17, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python | 156 | 22 | 규칙: 고정 선언을 바꿈 5, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 규칙: 허용되지 않은 연산 8, 컴파일 오류 2, 형식: 본문 구간 밖을 다르게 보냄 3, 형식: 코드 블록이 닫히지 않음 3 |
| qwen2.5:3b | java | 136 | 62 | 규칙: 고정 선언을 바꿈 2, 규칙: 허용되지 않은 연산 2, 컴파일 오류 10, 형식: 본문 구간 밖을 다르게 보냄 23, 형식: 선언에서 지정자가 빠짐 24, 형식: 코드 블록이 여러 개 1 |
| qwen2.5:3b | python | 153 | 42 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 형식: 본문 구간 밖을 다르게 보냄 41 |

- "받은 답"은 시도 기록의 수입니다. 사례를 돈 답(통과, 사례 실패, 시간 초과)은 사유를 세지 않습니다.
- 사유 이름은 실행기가 쓰는 정해진 문장에 맞춰 붙였습니다. 기록의 글 자체는 옮기지 않았습니다.

## 막힌 연산의 이름

| 모델 | 언어 | 이름별 답 수 |
|---|---|---|
| gemma2:2b | java | `java/util/Comparator.naturalOrder` 1, `java/util/Map.values` 1 |
| gemma2:2b | python | `Try` 2 |
| llama3.2:3b | java | `java/lang/IndexOutOfBoundsException` 1, `java/lang/UnsupportedOperationException` 1, `java/util/Collections.frequency` 1, `java/util/Map.values` 1 |
| llama3.2:3b | python | `ImportFrom` 4, `_` 2, `indirect or unsupported call` 2 |
| qwen2.5:3b | java | `java/util/Collections.rotate` 1, `java/util/stream/Stream.count` 1 |

- 정책 검사기가 막은 연산의 이름입니다. 식별자 모양이 아니어서 적지 않은 것 0개.

## 규칙 위반으로 끝난 실행

| 모델 | 실행 | 받지 못한 후보 |
|---|---:|---:|
| gemma2:2b | 4 | - |
| llama3.2:3b | 22 | - |
| qwen2.5:3b | 5 | - |

- 규칙 위반은 실행을 즉시 끝냅니다. "받지 못한 후보"는 후보 선택 흐름에서 그 뒤에 남아 있던 후보 수입니다.

## 과제별 (사례를 돌지 못한 답이 있는 칸)

| 모델 | 과제 | 통과 / 실행 | 사유별 수 |
|---|---|---:|---|
| gemma2:2b | java-count-distinct | 3/3 | 컴파일 오류 1 |
| gemma2:2b | java-count-greater | 2/3 | 규칙: 허용되지 않은 연산 1 |
| gemma2:2b | java-dedupe-first-occurrence | 0/3 | 컴파일 오류 3 |
| gemma2:2b | java-evens-first | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 1, 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-has-pair-sum | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| gemma2:2b | java-most-frequent | 0/3 | 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-prefix-max | 2/3 | 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-two-sum-indices | 0/3 | 규칙: 허용되지 않은 연산 1, 형식: 본문 구간 밖을 다르게 보냄 4 |
| gemma2:2b | java-unique-only | 1/3 | 컴파일 오류 3 |
| gemma2:2b | python-remove-value | 1/3 | 규칙: 허용되지 않은 연산 2 |
| gemma2:2b | python-smallest-missing-positive | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| gemma2:2b | python-swap-pairs | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | java-chunk-sums | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 2 |
| llama3.2:3b | java-collapse-runs | 1/3 | 컴파일 오류 8 |
| llama3.2:3b | java-count-distinct | 2/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-count-greater | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-dedupe-first-occurrence | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 1 |
| llama3.2:3b | java-evens-first | 1/3 | 컴파일 오류 4, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-has-pair-sum | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-insert-position | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 4, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-is-sorted | 2/3 | 컴파일 오류 3 |
| llama3.2:3b | java-local-peaks | 1/3 | 컴파일 오류 4 |
| llama3.2:3b | java-max-adjacent-diff | 2/3 | 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 3, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-prefix-max | 2/3 | 컴파일 오류 3 |
| llama3.2:3b | java-remove-value | 3/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-rotate-left | 0/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 4 |
| llama3.2:3b | java-running-sum | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 3 |
| llama3.2:3b | java-second-largest | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-smallest-missing-positive | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | java-sum-evens | 1/3 | 컴파일 오류 7 |
| llama3.2:3b | java-swap-pairs | 1/3 | 컴파일 오류 5 |
| llama3.2:3b | java-two-sum-indices | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 4 |
| llama3.2:3b | java-unique-only | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | python-chunk-sums | 0/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-collapse-runs | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-count-distinct | 1/3 | 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-dedupe-first-occurrence | 0/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-evens-first | 1/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-longest-run | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-majority-value | 1/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-max-adjacent-diff | 1/3 | 규칙: 허용되지 않은 연산 1, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-most-frequent | 1/3 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 2 |
| llama3.2:3b | python-smallest-missing-positive | 1/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | python-swap-pairs | 0/3 | 규칙: 고정 선언을 바꿈 2 |
| llama3.2:3b | python-two-sum-indices | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 본문 구간 밖을 다르게 보냄 3, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-unique-only | 1/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-collapse-runs | 0/3 | 형식: 선언에서 지정자가 빠짐 6 |
| qwen2.5:3b | java-count-greater | 1/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 3 |
| qwen2.5:3b | java-dedupe-first-occurrence | 2/3 | 형식: 선언에서 지정자가 빠짐 3 |
| qwen2.5:3b | java-evens-first | 1/3 | 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | java-is-palindrome | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 2, 형식: 코드 블록이 여러 개 1 |
| qwen2.5:3b | java-longest-run | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | java-majority-value | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | java-most-frequent | 0/3 | 컴파일 오류 4 |
| qwen2.5:3b | java-remove-value | 1/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-rotate-left | 0/3 | 규칙: 허용되지 않은 연산 1, 형식: 선언에서 지정자가 빠짐 6 |
| qwen2.5:3b | java-second-largest | 2/3 | 컴파일 오류 3 |
| qwen2.5:3b | java-smallest-missing-positive | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | java-swap-pairs | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | java-two-sum-indices | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 7 |
| qwen2.5:3b | python-count-distinct | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python-has-pair-sum | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-longest-run | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | python-majority-value | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-max-adjacent-diff | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | python-prefix-max | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python-running-sum | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-second-largest | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | python-smallest-missing-positive | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 9 |
| qwen2.5:3b | python-sum-evens | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-unique-only | 2/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |

- Java와 Python 과제는 같은 문제를 공유하므로 과제 수를 독립 표본으로 읽지 않습니다.
