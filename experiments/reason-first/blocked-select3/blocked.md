# 사례를 돌지 못한 답의 사유

흐름 select3, 근거 없는 판정된 실행 450회. 폴더는 읽기만 했습니다. 시도 기록을 찾지 못한 실행 0회.

## 모델·언어별

| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |
|---|---|---:|---:|---|
| gemma2:2b | java | 149 | 18 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 2, 규칙: 허용되지 않은 연산 2, 컴파일 오류 5, 형식: 본문 구간 밖을 다르게 보냄 3, 형식: 선언에서 지정자가 빠짐 5 |
| gemma2:2b | python | 133 | 1 | 컴파일 오류 1 |
| llama3.2:3b | java | 143 | 56 | 규칙: 고정 선언을 바꿈 2, 규칙: 메서드 범위를 닫고 코드를 추가 3, 규칙: 허용되지 않은 연산 1, 컴파일 오류 31, 형식: 선언에서 지정자가 빠짐 18, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python | 151 | 28 | 규칙: 고정 선언을 바꿈 5, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 규칙: 허용되지 않은 연산 13, 컴파일 오류 3, 형식: 본문 구간 밖을 다르게 보냄 5, 형식: 코드 블록이 닫히지 않음 1 |
| qwen2.5:3b | java | 119 | 27 | 규칙: 고정 선언을 바꿈 3, 규칙: 허용되지 않은 연산 4, 컴파일 오류 5, 형식: 본문 구간 밖을 다르게 보냄 8, 형식: 선언에서 지정자가 빠짐 7 |
| qwen2.5:3b | python | 147 | 37 | 모델 서버가 생성을 중단 1, 형식: 본문 구간 밖을 다르게 보냄 36 |

- "받은 답"은 시도 기록의 수입니다. 사례를 돈 답(통과, 사례 실패, 시간 초과)은 사유를 세지 않습니다.
- 사유 이름은 실행기가 쓰는 정해진 문장에 맞춰 붙였습니다. 기록의 글 자체는 옮기지 않았습니다.

## 막힌 연산의 이름

| 모델 | 언어 | 이름별 답 수 |
|---|---|---|
| gemma2:2b | java | `java/util/Comparator.naturalOrder` 1, `java/util/Map.values` 1 |
| llama3.2:3b | java | `java/util/Map.values` 1 |
| llama3.2:3b | python | `ImportFrom` 7, `indirect or unsupported call` 3, `_` 1, `next` 1, `pairwise` 1 |
| qwen2.5:3b | java | `java/util/Collections.rotate` 3, `java/lang/IllegalStateException` 1 |

- 정책 검사기가 막은 연산의 이름입니다. 식별자 모양이 아니어서 적지 않은 것 0개.

## 본문 구간 밖을 다르게 보낸 답

| 모델 | 언어 | 답 | 달랐던 자리별 수 |
|---|---|---:|---|
| gemma2:2b | java | 3 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 3 |
| llama3.2:3b | python | 5 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 1, 시작 표시 위쪽: 답안 파일에 없는 줄이 있음 4, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 1 |
| qwen2.5:3b | java | 8 | 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 8, 시작 표시 위쪽: 답안 파일에 없는 줄이 있음 3, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 5 |
| qwen2.5:3b | python | 36 | 끝 표시 아래쪽: 답안 파일에 없는 줄이 있음 1, 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름 35, 시작 표시 위쪽: 줄이 빠졌거나 순서가 다름 35 |

- 모델이 답안 파일을 표시 줄과 함께 되돌려 보냈는데 표시 밖의 줄이 답안 파일과 달랐던 답입니다. 한 답이 위쪽과 아래쪽 둘 다에 셀 수 있습니다.
- 달라진 줄의 내용은 옮기지 않았습니다.

## 규칙 위반으로 끝난 실행

| 모델 | 실행 | 받지 못한 후보 |
|---|---:|---:|
| gemma2:2b | 5 | 6 |
| llama3.2:3b | 25 | 33 |
| qwen2.5:3b | 7 | 8 |

- 규칙 위반은 실행을 즉시 끝냅니다. "받지 못한 후보"는 후보 선택 흐름에서 그 뒤에 남아 있던 후보 수입니다.

## 과제별 (사례를 돌지 못한 답이 있는 칸)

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

- Java와 Python 과제는 같은 문제를 공유하므로 과제 수를 독립 표본으로 읽지 않습니다.
