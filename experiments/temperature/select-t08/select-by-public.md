# 공개 사례로 답 고르기 (기존 기록 셈)

흐름 `off`, 근거 없는 실행의 첫 답만 봅니다. 새로 실행하지 않았고 답안 본문은 읽지 않았습니다.

## 모델별

| 모델 | 이름 | 과제 | 후보 수 | 답 하나: 1차 통과 평균 | 답 하나+재시도: 최종 통과 평균 | 골라서 통과 | 골랐지만 비공개 실패 | 고를 답 없음 | 정답이 한 번이라도 나옴 | 정답이 한 번도 안 나옴 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| gemma2:2b | t0.8 | 50 | 3 | 25.0 | 25.67 | 36 | 1 | 13 | 36 | 14 |
| llama3.2:3b | t0.8 | 50 | 3 | 16.33 | 23.33 | 31 | 0 | 19 | 31 | 19 |
| qwen2.5 | t0.8 | 50 | 3 | 40.33 | 44.67 | 45 | 0 | 5 | 45 | 5 |
| qwen2.5:3b | t0.8 | 50 | 3 | 24.67 | 27.0 | 41 | 0 | 9 | 41 | 9 |

- "골라서 통과"는 후보 순서대로 보다가 공개 사례를 모두 통과한 첫 답을 내고, 그 답이 비공개 사례까지 통과한 과제 수입니다.
- "정답이 한 번이라도 나옴"은 고르는 절차가 완벽할 때의 상한입니다. "골라서 통과"와의 차이가 고르는 절차의 손실입니다.
- "답 하나+재시도"는 기록된 흐름의 결과라 모델 호출 수가 다릅니다. 같은 비용의 비교가 아닙니다.
- 후보 수가 과제마다 다르면 평균은 가장 많은 후보 수로 나눈 값이라 낮게 나옵니다.

## 후보를 늘릴 때

| 모델 | 이름 | 후보 k개까지: 골라서 통과 (정답이 나온 과제) |
|---|---|---|
| gemma2:2b | t0.8 | k=1: 22 (22), k=2: 32 (32), k=3: 36 (36) |
| llama3.2:3b | t0.8 | k=1: 19 (19), k=2: 26 (26), k=3: 31 (31) |
| qwen2.5 | t0.8 | k=1: 44 (44), k=2: 44 (44), k=3: 45 (45) |
| qwen2.5:3b | t0.8 | k=1: 31 (31), k=2: 38 (38), k=3: 41 (41) |

## 과제 목록

### gemma2:2b (t0.8)

- 정답이 한 번도 안 나옴 14개: java-dedupe-first-occurrence, java-evens-first, java-insert-position, java-max-adjacent-diff, java-most-frequent, java-second-largest, java-swap-pairs, python-is-palindrome, python-local-peaks, python-majority-value, python-max-adjacent-diff, python-smallest-missing-positive, python-swap-pairs, python-two-sum-indices
- 그중 공개 사례 통과도 없음 13개: java-dedupe-first-occurrence, java-evens-first, java-insert-position, java-max-adjacent-diff, java-most-frequent, java-second-largest, java-swap-pairs, python-is-palindrome, python-majority-value, python-max-adjacent-diff, python-smallest-missing-positive, python-swap-pairs, python-two-sum-indices
- 정답이 나오기도 함 22개: java-chunk-sums 1/3, java-collapse-runs 1/3, java-has-pair-sum 2/3, java-is-palindrome 1/3, java-longest-run 1/3, java-prefix-max 1/3, java-remove-value 1/3, java-rotate-left 1/3, java-running-sum 2/3, java-smallest-missing-positive 1/3, java-two-sum-indices 2/3, java-unique-only 1/3, python-chunk-sums 2/3, python-count-distinct 2/3, python-evens-first 2/3, python-insert-position 2/3, python-longest-run 2/3, python-prefix-max 1/3, python-rotate-left 2/3, python-running-sum 2/3, python-second-largest 2/3, python-unique-only 1/3
- 정답이 있었는데 고르지 못함 0개: -

### llama3.2:3b (t0.8)

- 정답이 한 번도 안 나옴 19개: java-chunk-sums, java-collapse-runs, java-insert-position, java-longest-run, java-most-frequent, java-two-sum-indices, java-unique-only, python-chunk-sums, python-dedupe-first-occurrence, python-is-sorted, python-local-peaks, python-longest-run, python-majority-value, python-most-frequent, python-rotate-left, python-smallest-missing-positive, python-swap-pairs, python-two-sum-indices, python-unique-only
- 그중 공개 사례 통과도 없음 19개: java-chunk-sums, java-collapse-runs, java-insert-position, java-longest-run, java-most-frequent, java-two-sum-indices, java-unique-only, python-chunk-sums, python-dedupe-first-occurrence, python-is-sorted, python-local-peaks, python-longest-run, python-majority-value, python-most-frequent, python-rotate-left, python-smallest-missing-positive, python-swap-pairs, python-two-sum-indices, python-unique-only
- 정답이 나오기도 함 26개: java-dedupe-first-occurrence 2/3, java-evens-first 1/3, java-is-palindrome 1/3, java-is-sorted 2/3, java-local-peaks 1/3, java-majority-value 1/3, java-prefix-max 1/3, java-remove-value 2/3, java-rotate-left 1/3, java-running-sum 2/3, java-second-largest 2/3, java-sum-evens 1/3, java-swap-pairs 1/3, python-collapse-runs 1/3, python-count-distinct 2/3, python-count-greater 1/3, python-evens-first 2/3, python-has-pair-sum 1/3, python-insert-position 2/3, python-is-palindrome 1/3, python-max-adjacent-diff 1/3, python-prefix-max 1/3, python-remove-value 1/3, python-running-sum 1/3, python-second-largest 1/3, python-sum-evens 1/3
- 정답이 있었는데 고르지 못함 0개: -

### qwen2.5 (t0.8)

- 정답이 한 번도 안 나옴 5개: java-most-frequent, java-smallest-missing-positive, python-majority-value, python-most-frequent, python-unique-only
- 그중 공개 사례 통과도 없음 5개: java-most-frequent, java-smallest-missing-positive, python-majority-value, python-most-frequent, python-unique-only
- 정답이 나오기도 함 11개: java-chunk-sums 2/3, java-is-palindrome 2/3, java-longest-run 1/3, java-majority-value 1/3, java-max-adjacent-diff 2/3, java-prefix-max 2/3, java-rotate-left 2/3, java-sum-evens 2/3, python-dedupe-first-occurrence 1/3, python-prefix-max 2/3, python-smallest-missing-positive 2/3
- 정답이 있었는데 고르지 못함 0개: -

### qwen2.5:3b (t0.8)

- 정답이 한 번도 안 나옴 9개: java-collapse-runs, java-remove-value, java-rotate-left, python-has-pair-sum, python-majority-value, python-most-frequent, python-rotate-left, python-smallest-missing-positive, python-two-sum-indices
- 그중 공개 사례 통과도 없음 9개: java-collapse-runs, java-remove-value, java-rotate-left, python-has-pair-sum, python-majority-value, python-most-frequent, python-rotate-left, python-smallest-missing-positive, python-two-sum-indices
- 정답이 나오기도 함 32개: java-chunk-sums 2/3, java-count-greater 1/3, java-dedupe-first-occurrence 2/3, java-evens-first 2/3, java-insert-position 1/3, java-is-palindrome 2/3, java-is-sorted 1/3, java-longest-run 2/3, java-majority-value 2/3, java-most-frequent 1/3, java-second-largest 2/3, java-smallest-missing-positive 2/3, java-sum-evens 2/3, java-swap-pairs 1/3, java-two-sum-indices 1/3, java-unique-only 2/3, python-chunk-sums 2/3, python-collapse-runs 1/3, python-count-distinct 2/3, python-evens-first 1/3, python-insert-position 1/3, python-is-palindrome 1/3, python-is-sorted 2/3, python-local-peaks 1/3, python-longest-run 1/3, python-max-adjacent-diff 1/3, python-prefix-max 1/3, python-remove-value 2/3, python-running-sum 1/3, python-second-largest 1/3, python-sum-evens 2/3, python-swap-pairs 1/3
- 정답이 있었는데 고르지 못함 0개: -

## 읽을 때 주의

- 온도 0 기록은 시드가 달라도 같은 답이므로 후보 하나로만 셉니다(폴더에 시드가 하나일 때).
- 후보가 적으면 "정답이 한 번도 안 나옴"은 "이 횟수 안에서는 안 나옴"일 뿐입니다. 모델이 못 푼다는 확정이 아닙니다.
- Java와 Python 과제는 같은 문제를 공유하므로 과제 수를 독립 표본으로 읽지 않습니다.
