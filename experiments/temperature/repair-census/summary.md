# 11차 학습 자료: 틀린 값을 낸 답안을 고쳐 통과한 사례

- 출처: experiments/baseline-2026-12-11, experiments/temperature/t04, experiments/temperature/t08
- 조건에 맞는 수정 28건에서 서로 다른 (고치기 전, 고친 뒤) 쌍을 과제당 최대 3개까지 골라 사례 19개.
- 사례가 있는 문제 9개, 과제 11개. 묶음 5개(문제 단위), 나눔 시드 1.
- 흐름별: base 17, basic 2
- 원래 답안을 낸 모델별: llama3.2:3b 11, qwen2.5 1, qwen2.5:3b 7

## 진행 여부

**자료 부족. 학습하지 않고 이 표를 먼저 보고합니다.**

- 사례 19개 (기준 40개 이상)
- 사례가 있는 문제 9개 (기준 10개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 17개 (기준 25개 이상)
- 묶음 1을 평가할 때 학습에 쓸 사례 17개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 16개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 13개 (기준 25개 이상)
- 묶음 4을 평가할 때 학습에 쓸 사례 13개 (기준 25개 이상)

## 쓰지 않은 수정 (별도 집계)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 16
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 58
- 과제당 상한을 넘어 뺀 서로 다른 수정: 3
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 15
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 38

## 묶음별

| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 사례 | 그 사례의 문제 수 | 평가 과제 수 |
|---|---|---|---|
| 0 | 17 | 7 | 10 |
| 1 | 17 | 8 | 10 |
| 2 | 16 | 6 | 10 |
| 3 | 13 | 8 | 10 |
| 4 | 13 | 7 | 10 |

## 문제별

| 묶음 | 문제 | 과제별 사례 수 |
|---|---|---|
| 0 | count-greater | java 0, python 0 |
| 0 | evens-first | java 1, python 0 |
| 0 | has-pair-sum | java 0, python 0 |
| 0 | local-peaks | java 0, python 0 |
| 0 | longest-run | java 0, python 1 |
| 1 | is-palindrome | java 0, python 2 |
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
| 3 | most-frequent | java 3, python 3 |
| 3 | remove-value | java 0, python 0 |
| 3 | running-sum | java 0, python 0 |
| 3 | sum-evens | java 0, python 0 |
| 4 | collapse-runs | java 0, python 0 |
| 4 | dedupe-first-occurrence | java 0, python 0 |
| 4 | is-sorted | java 1, python 3 |
| 4 | prefix-max | java 0, python 0 |
| 4 | two-sum-indices | java 2, python 0 |

## 사례 출처

| 사례 | 과제 | 실행 | 고치기 전 → 고친 뒤 시도 | 흐름 | 같은 수정이 나온 실행 수 | 공개 반례 수 |
|---|---|---|---|---|---|---|
| 1a68a17f45a2 | java-evens-first | experiments/temperature/t04 / 20261211T172658Z-java-evens-first-d2efd0 | 1 → 2 | base | 1 | 2 |
| fbd4eeba7453 | java-is-sorted | experiments/temperature/t08 / 20261211T131244Z-java-is-sorted-0c51bc | 1 → 2 | base | 1 | 1 |
| 0e952719607e | java-most-frequent | experiments/baseline-2026-12-11 / 20261210T213410Z-java-most-frequent-942b77 | 2 → 3 | basic | 1 | 1 |
| b032a329af84 | java-most-frequent | experiments/temperature/t04 / 20261211T164724Z-java-most-frequent-2e7536 | 1 → 2 | base | 1 | 3 |
| ff62ee84aa3b | java-most-frequent | experiments/temperature/t04 / 20261211T164642Z-java-most-frequent-7c1633 | 1 → 2 | base | 1 | 3 |
| 82b131fbc7cd | java-two-sum-indices | experiments/temperature/t08 / 20261211T141851Z-java-two-sum-indices-9e3880 | 1 → 2 | base | 1 | 3 |
| 2e3e16ccb8b5 | java-two-sum-indices | experiments/temperature/t08 / 20261211T141724Z-java-two-sum-indices-1d8583 | 1 → 2 | base | 1 | 1 |
| 5eceff6012fc | java-unique-only | experiments/baseline-2026-12-11 / 20261210T232347Z-java-unique-only-d9d2a3 | 2 → 3 | base | 1 | 4 |
| c024d2cac09e | python-is-palindrome | experiments/baseline-2026-12-11 / 20261210T221539Z-python-is-palindrome-380133 | 3 → 4 | basic | 1 | 1 |
| 1e54fcf7dd45 | python-is-palindrome | experiments/temperature/t08 / 20261211T142721Z-python-is-palindrome-3354e4 | 1 → 2 | base | 1 | 2 |
| 9b99db42f4e9 | python-is-sorted | experiments/baseline-2026-12-11 / 20261210T233936Z-python-is-sorted-8a4148 | 1 → 2 | base | 2 | 1 |
| cb9fa7a49c0b | python-is-sorted | experiments/temperature/t08 / 20261211T142828Z-python-is-sorted-a54b1f | 1 → 2 | base | 1 | 1 |
| 2d7428448c24 | python-is-sorted | experiments/temperature/t08 / 20261211T142810Z-python-is-sorted-2bef93 | 1 → 2 | base | 1 | 1 |
| e87c021a547b | python-longest-run | experiments/temperature/t08 / 20261211T143003Z-python-longest-run-9108a7 | 1 → 2 | base | 1 | 1 |
| f3e272467d53 | python-max-adjacent-diff | experiments/baseline-2026-12-11 / 20261210T234426Z-python-max-adjacent-diff-47923f | 1 → 2 | base | 3 | 1 |
| 17ca86e4e118 | python-most-frequent | experiments/temperature/t04 / 20261211T171122Z-python-most-frequent-d756dd | 1 → 2 | base | 3 | 3 |
| e768236fedd6 | python-most-frequent | experiments/temperature/t04 / 20261211T171141Z-python-most-frequent-a40858 | 1 → 2 | base | 1 | 3 |
| adf2a9f05cdd | python-most-frequent | experiments/temperature/t08 / 20261211T125027Z-python-most-frequent-756662 | 1 → 2 | base | 1 | 2 |
| 11a58be0cf4d | python-second-largest | experiments/baseline-2026-12-11 / 20261210T235023Z-python-second-largest-a26780 | 1 → 2 | base | 2 | 2 |
