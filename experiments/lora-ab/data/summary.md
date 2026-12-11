# 11차 학습 자료: 틀린 값을 낸 답안을 고쳐 통과한 사례

- 출처: experiments/baseline-2026-12-11
- 조건에 맞는 수정 11건에서 서로 다른 (고치기 전, 고친 뒤) 쌍을 과제당 최대 3개까지 골라 사례 7개.
- 사례가 있는 문제 6개, 과제 6개. 묶음 5개(문제 단위), 나눔 시드 1.
- 흐름별: base 4, basic 3
- 원래 답안을 낸 모델별: llama3.2:3b 5, qwen2.5:3b 2

## 진행 여부

**자료 부족. 학습하지 않고 이 표를 먼저 보고합니다.**

- 사례 7개 (기준 40개 이상)
- 사례가 있는 문제 6개 (기준 10개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 7개 (기준 25개 이상)
- 묶음 1을 평가할 때 학습에 쓸 사례 6개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 4개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 6개 (기준 25개 이상)
- 묶음 4을 평가할 때 학습에 쓸 사례 5개 (기준 25개 이상)

## 쓰지 않은 수정 (별도 집계)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 16
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 21
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 8
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 13

## 묶음별

| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 사례 | 그 사례의 문제 수 | 평가 과제 수 |
|---|---|---|---|
| 0 | 7 | 6 | 10 |
| 1 | 6 | 5 | 10 |
| 2 | 4 | 3 | 10 |
| 3 | 6 | 5 | 10 |
| 4 | 5 | 5 | 10 |

## 문제별

| 묶음 | 문제 | 과제별 사례 수 |
|---|---|---|
| 0 | count-greater | java 0, python 0 |
| 0 | evens-first | java 0, python 0 |
| 0 | has-pair-sum | java 0, python 0 |
| 0 | local-peaks | java 0, python 0 |
| 0 | longest-run | java 0, python 0 |
| 1 | is-palindrome | java 0, python 1 |
| 1 | majority-value | java 0, python 0 |
| 1 | rotate-left | java 0, python 0 |
| 1 | smallest-missing-positive | java 0, python 0 |
| 1 | swap-pairs | java 0, python 0 |
| 2 | chunk-sums | java 0, python 0 |
| 2 | count-distinct | java 0, python 0 |
| 2 | max-adjacent-diff | java 0, python 1 |
| 2 | second-largest | java 0, python 1 |
| 2 | unique-only | java 1, python 0 |
| 3 | insert-position | java 0, python 0 |
| 3 | most-frequent | java 1, python 0 |
| 3 | remove-value | java 0, python 0 |
| 3 | running-sum | java 0, python 0 |
| 3 | sum-evens | java 0, python 0 |
| 4 | collapse-runs | java 0, python 0 |
| 4 | dedupe-first-occurrence | java 0, python 0 |
| 4 | is-sorted | java 0, python 2 |
| 4 | prefix-max | java 0, python 0 |
| 4 | two-sum-indices | java 0, python 0 |

## 사례 출처

| 사례 | 과제 | 실행 | 고치기 전 → 고친 뒤 시도 | 흐름 | 같은 수정이 나온 실행 수 | 공개 반례 수 |
|---|---|---|---|---|---|---|
| 0e952719607e | java-most-frequent | experiments/baseline-2026-12-11 / 20261210T213410Z-java-most-frequent-942b77 | 2 → 3 | basic | 1 | 1 |
| 5eceff6012fc | java-unique-only | experiments/baseline-2026-12-11 / 20261210T232347Z-java-unique-only-d9d2a3 | 2 → 3 | base | 1 | 4 |
| c024d2cac09e | python-is-palindrome | experiments/baseline-2026-12-11 / 20261210T221539Z-python-is-palindrome-380133 | 3 → 4 | basic | 1 | 1 |
| 9b99db42f4e9 | python-is-sorted | experiments/baseline-2026-12-11 / 20261210T233936Z-python-is-sorted-8a4148 | 1 → 2 | base | 2 | 1 |
| 67e8c86d465f | python-is-sorted | experiments/baseline-2026-12-11 / 20261210T234011Z-python-is-sorted-a96a4a | 1 → 2 | basic | 1 | 1 |
| f3e272467d53 | python-max-adjacent-diff | experiments/baseline-2026-12-11 / 20261210T234426Z-python-max-adjacent-diff-47923f | 1 → 2 | base | 3 | 1 |
| 11a58be0cf4d | python-second-largest | experiments/baseline-2026-12-11 / 20261210T235023Z-python-second-largest-a26780 | 1 → 2 | base | 2 | 2 |
