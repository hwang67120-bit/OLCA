# 공개 사례로 답 고르기 (기존 기록 셈)

흐름 `off`, 근거 없는 실행의 첫 답만 봅니다. 새로 실행하지 않았고 답안 본문은 읽지 않았습니다.

## 모델별

| 모델 | 이름 | 과제 | 후보 수 | 답 하나: 1차 통과 평균 | 답 하나+재시도: 최종 통과 평균 | 골라서 통과 | 골랐지만 비공개 실패 | 고를 답 없음 | 정답이 한 번이라도 나옴 | 정답이 한 번도 안 나옴 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| gemma2:2b | t0 | 50 | 1 | 27.0 | 27.0 | 27 | 0 | 23 | 27 | 23 |
| gemma2:2b | t0.4 | 50 | 3 | 24.33 | 24.67 | 34 | 1 | 15 | 34 | 16 |
| gemma2:2b | t0.8 | 50 | 3 | 25.0 | 25.67 | 36 | 1 | 13 | 36 | 14 |
| gemma2:2b | t0+t0.4+t0.8 | 50 | 7 | 25.0 | 25.43 | 38 | 1 | 11 | 38 | 12 |
| llama3.2:3b | t0 | 50 | 1 | 24.0 | 35.0 | 24 | 1 | 25 | 24 | 26 |
| llama3.2:3b | t0.4 | 50 | 3 | 21.67 | 28.67 | 34 | 2 | 14 | 35 | 15 |
| llama3.2:3b | t0.8 | 50 | 3 | 16.33 | 23.33 | 31 | 0 | 19 | 31 | 19 |
| llama3.2:3b | t0+t0.4+t0.8 | 50 | 7 | 19.71 | 27.29 | 39 | 2 | 9 | 41 | 9 |
| qwen2.5 | t0 | 50 | 1 | 41.0 | 45.0 | 41 | 0 | 9 | 41 | 9 |
| qwen2.5 | t0.4 | 50 | 3 | 39.67 | 43.67 | 43 | 0 | 7 | 43 | 7 |
| qwen2.5 | t0.8 | 50 | 3 | 40.33 | 44.67 | 45 | 0 | 5 | 45 | 5 |
| qwen2.5 | t0+t0.4+t0.8 | 50 | 7 | 40.14 | 44.29 | 45 | 0 | 5 | 45 | 5 |
| qwen2.5:3b | t0 | 50 | 1 | 27.0 | 29.0 | 27 | 1 | 22 | 27 | 23 |
| qwen2.5:3b | t0.4 | 50 | 3 | 27.0 | 30.0 | 33 | 1 | 16 | 33 | 17 |
| qwen2.5:3b | t0.8 | 50 | 3 | 24.67 | 27.0 | 41 | 0 | 9 | 41 | 9 |
| qwen2.5:3b | t0+t0.4+t0.8 | 50 | 7 | 26.0 | 28.57 | 40 | 2 | 8 | 42 | 8 |

- "골라서 통과"는 후보 순서대로 보다가 공개 사례를 모두 통과한 첫 답을 내고, 그 답이 비공개 사례까지 통과한 과제 수입니다.
- "정답이 한 번이라도 나옴"은 고르는 절차가 완벽할 때의 상한입니다. "골라서 통과"와의 차이가 고르는 절차의 손실입니다.
- "답 하나+재시도"는 기록된 흐름의 결과라 모델 호출 수가 다릅니다. 같은 비용의 비교가 아닙니다.
- 후보 수가 과제마다 다르면 평균은 가장 많은 후보 수로 나눈 값이라 낮게 나옵니다.

## 후보를 늘릴 때

| 모델 | 이름 | 후보 k개까지: 골라서 통과 (정답이 나온 과제) |
|---|---|---|
| gemma2:2b | t0 | k=1: 27 (27) |
| gemma2:2b | t0.4 | k=1: 24 (24), k=2: 30 (30), k=3: 34 (34) |
| gemma2:2b | t0.8 | k=1: 22 (22), k=2: 32 (32), k=3: 36 (36) |
| gemma2:2b | t0+t0.4+t0.8 | k=1: 27 (27), k=2: 30 (30), k=3: 33 (33), k=4: 34 (34), k=5: 35 (35), k=6: 35 (35), k=7: 38 (38) |
| llama3.2:3b | t0 | k=1: 24 (24) |
| llama3.2:3b | t0.4 | k=1: 22 (22), k=2: 31 (32), k=3: 34 (35) |
| llama3.2:3b | t0.8 | k=1: 19 (19), k=2: 26 (26), k=3: 31 (31) |
| llama3.2:3b | t0+t0.4+t0.8 | k=1: 24 (24), k=2: 28 (28), k=3: 32 (33), k=4: 34 (35), k=5: 36 (38), k=6: 36 (38), k=7: 39 (41) |
| qwen2.5 | t0 | k=1: 41 (41) |
| qwen2.5 | t0.4 | k=1: 40 (40), k=2: 42 (42), k=3: 43 (43) |
| qwen2.5 | t0.8 | k=1: 44 (44), k=2: 44 (44), k=3: 45 (45) |
| qwen2.5 | t0+t0.4+t0.8 | k=1: 41 (41), k=2: 41 (41), k=3: 42 (42), k=4: 43 (43), k=5: 44 (44), k=6: 44 (44), k=7: 45 (45) |
| qwen2.5:3b | t0 | k=1: 27 (27) |
| qwen2.5:3b | t0.4 | k=1: 29 (29), k=2: 33 (33), k=3: 33 (33) |
| qwen2.5:3b | t0.8 | k=1: 31 (31), k=2: 38 (38), k=3: 41 (41) |
| qwen2.5:3b | t0+t0.4+t0.8 | k=1: 27 (27), k=2: 32 (33), k=3: 33 (34), k=4: 33 (34), k=5: 39 (41), k=6: 39 (41), k=7: 40 (42) |

## 과제 목록

### gemma2:2b (t0+t0.4+t0.8)

- 정답이 한 번도 안 나옴 12개: java-evens-first, java-insert-position, java-max-adjacent-diff, java-most-frequent, java-second-largest, java-swap-pairs, python-is-palindrome, python-local-peaks, python-max-adjacent-diff, python-smallest-missing-positive, python-swap-pairs, python-two-sum-indices
- 그중 공개 사례 통과도 없음 11개: java-evens-first, java-insert-position, java-max-adjacent-diff, java-most-frequent, java-second-largest, java-swap-pairs, python-is-palindrome, python-max-adjacent-diff, python-smallest-missing-positive, python-swap-pairs, python-two-sum-indices
- 정답이 나오기도 함 26개: java-chunk-sums 4/7, java-collapse-runs 3/7, java-dedupe-first-occurrence 1/7, java-has-pair-sum 6/7, java-is-palindrome 2/7, java-local-peaks 5/7, java-longest-run 1/7, java-majority-value 5/7, java-prefix-max 4/7, java-remove-value 1/7, java-rotate-left 1/7, java-running-sum 4/7, java-smallest-missing-positive 2/7, java-two-sum-indices 5/7, java-unique-only 2/7, python-chunk-sums 6/7, python-count-distinct 4/7, python-evens-first 5/7, python-insert-position 6/7, python-longest-run 5/7, python-majority-value 1/7, python-prefix-max 1/7, python-rotate-left 4/7, python-running-sum 5/7, python-second-largest 4/7, python-unique-only 4/7
- 정답이 있었는데 고르지 못함 0개: -

### llama3.2:3b (t0+t0.4+t0.8)

- 정답이 한 번도 안 나옴 9개: java-chunk-sums, java-collapse-runs, java-most-frequent, java-unique-only, python-dedupe-first-occurrence, python-is-sorted, python-most-frequent, python-two-sum-indices, python-unique-only
- 그중 공개 사례 통과도 없음 9개: java-chunk-sums, java-collapse-runs, java-most-frequent, java-unique-only, python-dedupe-first-occurrence, python-is-sorted, python-most-frequent, python-two-sum-indices, python-unique-only
- 정답이 나오기도 함 39개: java-count-greater 6/7, java-dedupe-first-occurrence 6/7, java-evens-first 3/7, java-has-pair-sum 6/7, java-insert-position 2/7, java-is-palindrome 1/7, java-is-sorted 6/7, java-local-peaks 4/7, java-longest-run 3/7, java-majority-value 3/7, java-prefix-max 3/7, java-remove-value 4/7, java-rotate-left 5/7, java-running-sum 2/7, java-second-largest 5/7, java-smallest-missing-positive 6/7, java-sum-evens 3/7, java-swap-pairs 5/7, java-two-sum-indices 2/7, python-chunk-sums 1/7, python-collapse-runs 2/7, python-count-distinct 3/7, python-count-greater 1/7, python-evens-first 5/7, python-has-pair-sum 2/7, python-insert-position 6/7, python-is-palindrome 5/7, python-local-peaks 3/7, python-longest-run 1/7, python-majority-value 1/7, python-max-adjacent-diff 1/7, python-prefix-max 4/7, python-remove-value 3/7, python-rotate-left 3/7, python-running-sum 1/7, python-second-largest 2/7, python-smallest-missing-positive 1/7, python-sum-evens 1/7, python-swap-pairs 3/7
- 정답이 있었는데 고르지 못함 2개: java-is-palindrome, python-chunk-sums

### qwen2.5 (t0+t0.4+t0.8)

- 정답이 한 번도 안 나옴 5개: java-most-frequent, java-smallest-missing-positive, python-majority-value, python-most-frequent, python-unique-only
- 그중 공개 사례 통과도 없음 5개: java-most-frequent, java-smallest-missing-positive, python-majority-value, python-most-frequent, python-unique-only
- 정답이 나오기도 함 14개: java-chunk-sums 6/7, java-dedupe-first-occurrence 6/7, java-insert-position 4/7, java-is-palindrome 6/7, java-longest-run 1/7, java-majority-value 5/7, java-max-adjacent-diff 5/7, java-prefix-max 5/7, java-rotate-left 5/7, java-sum-evens 6/7, java-two-sum-indices 5/7, python-dedupe-first-occurrence 3/7, python-prefix-max 2/7, python-smallest-missing-positive 5/7
- 정답이 있었는데 고르지 못함 0개: -

### qwen2.5:3b (t0+t0.4+t0.8)

- 정답이 한 번도 안 나옴 8개: java-collapse-runs, java-remove-value, java-rotate-left, python-has-pair-sum, python-most-frequent, python-rotate-left, python-smallest-missing-positive, python-two-sum-indices
- 그중 공개 사례 통과도 없음 8개: java-collapse-runs, java-remove-value, java-rotate-left, python-has-pair-sum, python-most-frequent, python-rotate-left, python-smallest-missing-positive, python-two-sum-indices
- 정답이 나오기도 함 35개: java-chunk-sums 2/7, java-count-greater 4/7, java-dedupe-first-occurrence 6/7, java-evens-first 6/7, java-insert-position 5/7, java-is-palindrome 3/7, java-is-sorted 4/7, java-longest-run 5/7, java-majority-value 6/7, java-most-frequent 2/7, java-second-largest 4/7, java-smallest-missing-positive 5/7, java-sum-evens 6/7, java-swap-pairs 1/7, java-two-sum-indices 1/7, java-unique-only 6/7, python-chunk-sums 5/7, python-collapse-runs 5/7, python-count-distinct 6/7, python-count-greater 6/7, python-evens-first 2/7, python-insert-position 2/7, python-is-palindrome 3/7, python-is-sorted 6/7, python-local-peaks 2/7, python-longest-run 1/7, python-majority-value 3/7, python-max-adjacent-diff 1/7, python-prefix-max 1/7, python-remove-value 6/7, python-running-sum 4/7, python-second-largest 1/7, python-sum-evens 6/7, python-swap-pairs 1/7, python-unique-only 6/7
- 정답이 있었는데 고르지 못함 2개: java-chunk-sums, java-is-palindrome

## 읽을 때 주의

- 온도 0 기록은 시드가 달라도 같은 답이므로 후보 하나로만 셉니다(폴더에 시드가 하나일 때).
- 후보가 적으면 "정답이 한 번도 안 나옴"은 "이 횟수 안에서는 안 나옴"일 뿐입니다. 모델이 못 푼다는 확정이 아닙니다.
- Java와 Python 과제는 같은 문제를 공유하므로 과제 수를 독립 표본으로 읽지 않습니다.
