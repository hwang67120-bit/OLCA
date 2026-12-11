# 같은 조건 반복 대조 (A/A)

A: `experiments/lora-aa/eval/s1-1/fold-0`, `experiments/lora-aa/eval/s1-1/fold-1`, `experiments/lora-aa/eval/s1-1/fold-2`, `experiments/lora-aa/eval/s1-1/fold-3`, `experiments/lora-aa/eval/s1-1/fold-4` (기록 50, 중복 0)
B: `experiments/lora-aa/eval/s1b/fold-0`, `experiments/lora-aa/eval/s1b/fold-1`, `experiments/lora-aa/eval/s1b/fold-2`, `experiments/lora-aa/eval/s1b/fold-3`, `experiments/lora-aa/eval/s1b/fold-4` (기록 50, 중복 0)

## 실행 조건 대조

| 항목 | A | B |
|---|---|---|
| models | {"lora-fold0": "8b618e49c5541a0688024480f6520a395abff0c338e0ed6f6ab4aa1b755e587d", "lora-fold1": "175b372f88c893ffc2b6a577c229d33419db2a108949c3e3013161e685d104eb", "lora-fold2": "4cfe924111a602f2f89ba8ca44766e57580fe581103e29920bb233dbf3c6721f", "lora-fold3": "797fc173b3dfa65d401171aecc13edc6f1576485cbf88010213ca72b6236ffb5", "lora-fold4": "4b0d0ff1bb795afbbc21b69a50a434b5d7bcee32f9ca70190efa6ec3988c2996"} | {"lora-fold0": "f3f9dc3f3c1be6c85c833b7ea728f1e84ed45f5b29f73e95e6eb61bb6fa34546", "lora-fold1": "2c402e195f8a2cc89fe8f9faa53134067cdabec71239d0cc3eb967561f1dc9a4", "lora-fold2": "2d076e19a80d7ebd3ab48939920e8e885354da6d48f836d85a743611bc2d48f5", "lora-fold3": "1966f253531f59c9c3065157b31d454af9a5c1949876aee72fbcd85e52780bb9", "lora-fold4": "390e13305b59931f1b4c53c429d2d07e7d40f646dfd36f3e437173994d2024cf"} |

조건이 다르므로 아래 차이는 반복 흔들림만으로 읽을 수 없습니다.

## 조건별 차이

| 모델 | 근거 | 흐름 | 양쪽 기록 | A만 | B만 | 1차 통과 A/B | 최종 통과 A/B | 1차 결과 다름 | 시도 결과열 다름 | 상태 다름 | A만 통과 | B만 통과 |
|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| lora-fold0 | 없음 | off | 10 | 0 | 0 | 8 / 8 | 8 / 8 | 0 | 0 | 0 | 0 | 0 |
| lora-fold1 | 없음 | off | 10 | 0 | 0 | 3 / 4 | 3 / 4 | 1 | 1 | 1 | 0 | 1 |
| lora-fold2 | 없음 | off | 10 | 0 | 0 | 6 / 6 | 6 / 6 | 0 | 0 | 0 | 0 | 0 |
| lora-fold3 | 없음 | off | 10 | 0 | 0 | 8 / 8 | 8 / 8 | 0 | 0 | 0 | 0 | 0 |
| lora-fold4 | 없음 | off | 10 | 0 | 0 | 9 / 8 | 9 / 8 | 1 | 1 | 1 | 1 | 0 |

## 통과 여부가 갈린 과제

| 모델 | 흐름 | 쪽 | 과제 |
|---|---|---|---|
| lora-fold1 | off | B만 통과 | python-majority-value@101 |
| lora-fold4 | off | A만 통과 | java-dedupe-first-occurrence@101 |

## 1차 결과가 달라진 과제

| 모델 | 흐름 | 과제 |
|---|---|---|
| lora-fold1 | off | python-majority-value@101 |
| lora-fold4 | off | java-dedupe-first-occurrence@101 |
