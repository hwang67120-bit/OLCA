# 같은 조건 반복 대조 (A/A)

A: `experiments/lora-aa/eval/s1-1/fold-0`, `experiments/lora-aa/eval/s1-1/fold-1`, `experiments/lora-aa/eval/s1-1/fold-2`, `experiments/lora-aa/eval/s1-1/fold-3`, `experiments/lora-aa/eval/s1-1/fold-4` (기록 50, 중복 0)
B: `experiments/lora-aa/eval/s2/fold-0`, `experiments/lora-aa/eval/s2/fold-1`, `experiments/lora-aa/eval/s2/fold-2`, `experiments/lora-aa/eval/s2/fold-3`, `experiments/lora-aa/eval/s2/fold-4` (기록 50, 중복 0)

## 실행 조건 대조

| 항목 | A | B |
|---|---|---|
| models | {"lora-fold0": "8b618e49c5541a0688024480f6520a395abff0c338e0ed6f6ab4aa1b755e587d", "lora-fold1": "175b372f88c893ffc2b6a577c229d33419db2a108949c3e3013161e685d104eb", "lora-fold2": "4cfe924111a602f2f89ba8ca44766e57580fe581103e29920bb233dbf3c6721f", "lora-fold3": "797fc173b3dfa65d401171aecc13edc6f1576485cbf88010213ca72b6236ffb5", "lora-fold4": "4b0d0ff1bb795afbbc21b69a50a434b5d7bcee32f9ca70190efa6ec3988c2996"} | {"lora-fold0": "2ac4df89ad03ef2a4304034c060aa80b3bcda54ccc7e3e20645f287321dbc80d", "lora-fold1": "0a8b9aafdb373c896bc6d5a73d683ccb744294059ece910a847960d66e10d885", "lora-fold2": "21adf4a5dbac3f62682017f555c8e808644c95cec7b83ae81cb82fac2b1811c3", "lora-fold3": "751ea6e12652d39778e2b84eef6ea5895209183c22c24c849d2bac068a066578", "lora-fold4": "e97a6af281b249c386cfb46c6a29399a7948f79b11ebedb6606059fda6fa117c"} |

조건이 다르므로 아래 차이는 반복 흔들림만으로 읽을 수 없습니다.

## 조건별 차이

| 모델 | 근거 | 흐름 | 양쪽 기록 | A만 | B만 | 1차 통과 A/B | 최종 통과 A/B | 1차 결과 다름 | 시도 결과열 다름 | 상태 다름 | A만 통과 | B만 통과 |
|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| lora-fold0 | 없음 | off | 10 | 0 | 0 | 8 / 7 | 8 / 8 | 1 | 1 | 1 | 0 | 0 |
| lora-fold1 | 없음 | off | 10 | 0 | 0 | 3 / 5 | 3 / 5 | 2 | 2 | 2 | 0 | 2 |
| lora-fold2 | 없음 | off | 10 | 0 | 0 | 6 / 6 | 6 / 6 | 2 | 2 | 2 | 1 | 1 |
| lora-fold3 | 없음 | off | 10 | 0 | 0 | 8 / 8 | 8 / 8 | 2 | 2 | 2 | 1 | 1 |
| lora-fold4 | 없음 | off | 10 | 0 | 0 | 9 / 7 | 9 / 7 | 2 | 2 | 2 | 2 | 0 |

## 통과 여부가 갈린 과제

| 모델 | 흐름 | 쪽 | 과제 |
|---|---|---|---|
| lora-fold1 | off | B만 통과 | java-smallest-missing-positive@101, java-swap-pairs@101 |
| lora-fold2 | off | A만 통과 | python-second-largest@101 |
| lora-fold2 | off | B만 통과 | java-second-largest@101 |
| lora-fold3 | off | A만 통과 | python-insert-position@101 |
| lora-fold3 | off | B만 통과 | java-insert-position@101 |
| lora-fold4 | off | A만 통과 | java-dedupe-first-occurrence@101, python-two-sum-indices@101 |

## 1차 결과가 달라진 과제

| 모델 | 흐름 | 과제 |
|---|---|---|
| lora-fold0 | off | python-has-pair-sum@101 |
| lora-fold1 | off | java-smallest-missing-positive@101, java-swap-pairs@101 |
| lora-fold2 | off | java-second-largest@101, python-second-largest@101 |
| lora-fold3 | off | java-insert-position@101, python-insert-position@101 |
| lora-fold4 | off | java-dedupe-first-occurrence@101, python-two-sum-indices@101 |
