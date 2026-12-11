# 같은 조건 반복 대조 (A/A)

A: `experiments/lora-aa/eval/s2/fold-0`, `experiments/lora-aa/eval/s2/fold-1`, `experiments/lora-aa/eval/s2/fold-2`, `experiments/lora-aa/eval/s2/fold-3`, `experiments/lora-aa/eval/s2/fold-4` (기록 50, 중복 0)
B: `experiments/lora-leak/eval/leak-s2` (기록 50, 중복 0)

모델 이름을 무시하고 과제끼리 짝지었습니다. 양쪽은 서로 다른 모델이므로 반복 측정이 아닙니다.

## 실행 조건 대조

| 항목 | A | B |
|---|---|---|
| commit | "c391287dbfb21d1b3dd1272942706083bd844bb0" | "061388438d6bdb9574ffaf7142f4753a72592740" |
| models | {"lora-fold0": "2ac4df89ad03ef2a4304034c060aa80b3bcda54ccc7e3e20645f287321dbc80d", "lora-fold1": "0a8b9aafdb373c896bc6d5a73d683ccb744294059ece910a847960d66e10d885", "lora-fold2": "21adf4a5dbac3f62682017f555c8e808644c95cec7b83ae81cb82fac2b1811c3", "lora-fold3": "751ea6e12652d39778e2b84eef6ea5895209183c22c24c849d2bac068a066578", "lora-fold4": "e97a6af281b249c386cfb46c6a29399a7948f79b11ebedb6606059fda6fa117c"} | {"lora-leak-s2": "8c34e1cbf1d1effe1ba52e64f5aac772465be7d69391588dd535b8a212fbea19"} |

조건이 다르므로 아래 차이는 반복 흔들림만으로 읽을 수 없습니다.

## 조건별 차이

| 모델 | 근거 | 흐름 | 양쪽 기록 | A만 | B만 | 1차 통과 A/B | 최종 통과 A/B | 1차 결과 다름 | 시도 결과열 다름 | 상태 다름 | A만 통과 | B만 통과 |
|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| (모델 이름 무시) | 없음 | off | 50 | 0 | 0 | 33 / 48 | 34 / 48 | 18 | 18 | 17 | 1 | 15 |

## 통과 여부가 갈린 과제

| 모델 | 흐름 | 쪽 | 과제 |
|---|---|---|---|
| (모델 이름 무시) | off | A만 통과 | java-smallest-missing-positive@101 |
| (모델 이름 무시) | off | B만 통과 | java-dedupe-first-occurrence@101, java-evens-first@101, java-max-adjacent-diff@101, java-most-frequent@101, java-rotate-left@101, java-unique-only@101, python-evens-first@101, python-insert-position@101, python-majority-value@101, python-prefix-max@101, python-rotate-left@101, python-second-largest@101, python-swap-pairs@101, python-two-sum-indices@101, python-unique-only@101 |

## 1차 결과가 달라진 과제

| 모델 | 흐름 | 과제 |
|---|---|---|
| (모델 이름 무시) | off | java-dedupe-first-occurrence@101, java-evens-first@101, java-max-adjacent-diff@101, java-most-frequent@101, java-rotate-left@101, java-smallest-missing-positive@101, java-unique-only@101, python-evens-first@101, python-has-pair-sum@101, python-insert-position@101, python-majority-value@101, python-prefix-max@101, python-rotate-left@101, python-second-largest@101, python-smallest-missing-positive@101, python-swap-pairs@101, python-two-sum-indices@101, python-unique-only@101 |
