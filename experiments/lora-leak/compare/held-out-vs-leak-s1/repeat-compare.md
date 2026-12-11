# 같은 조건 반복 대조 (A/A)

A: `experiments/lora-aa/eval/s1-1/fold-0`, `experiments/lora-aa/eval/s1-1/fold-1`, `experiments/lora-aa/eval/s1-1/fold-2`, `experiments/lora-aa/eval/s1-1/fold-3`, `experiments/lora-aa/eval/s1-1/fold-4` (기록 50, 중복 0)
B: `experiments/lora-leak/eval/leak-s1` (기록 50, 중복 0)

모델 이름을 무시하고 과제끼리 짝지었습니다. 양쪽은 서로 다른 모델이므로 반복 측정이 아닙니다.

## 실행 조건 대조

| 항목 | A | B |
|---|---|---|
| commit | "c391287dbfb21d1b3dd1272942706083bd844bb0" | "061388438d6bdb9574ffaf7142f4753a72592740" |
| models | {"lora-fold0": "8b618e49c5541a0688024480f6520a395abff0c338e0ed6f6ab4aa1b755e587d", "lora-fold1": "175b372f88c893ffc2b6a577c229d33419db2a108949c3e3013161e685d104eb", "lora-fold2": "4cfe924111a602f2f89ba8ca44766e57580fe581103e29920bb233dbf3c6721f", "lora-fold3": "797fc173b3dfa65d401171aecc13edc6f1576485cbf88010213ca72b6236ffb5", "lora-fold4": "4b0d0ff1bb795afbbc21b69a50a434b5d7bcee32f9ca70190efa6ec3988c2996"} | {"lora-leak-s1": "2951be25b4f4b3ca8cb6695641a04c0009d0173b9c3be946082e79f29c4c8443"} |

조건이 다르므로 아래 차이는 반복 흔들림만으로 읽을 수 없습니다.

## 조건별 차이

| 모델 | 근거 | 흐름 | 양쪽 기록 | A만 | B만 | 1차 통과 A/B | 최종 통과 A/B | 1차 결과 다름 | 시도 결과열 다름 | 상태 다름 | A만 통과 | B만 통과 |
|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| (모델 이름 무시) | 없음 | off | 50 | 0 | 0 | 34 / 49 | 34 / 49 | 15 | 15 | 15 | 0 | 15 |

## 통과 여부가 갈린 과제

| 모델 | 흐름 | 쪽 | 과제 |
|---|---|---|---|
| (모델 이름 무시) | off | B만 통과 | java-evens-first@101, java-insert-position@101, java-max-adjacent-diff@101, java-most-frequent@101, java-rotate-left@101, java-second-largest@101, java-smallest-missing-positive@101, java-swap-pairs@101, java-unique-only@101, python-evens-first@101, python-majority-value@101, python-rotate-left@101, python-smallest-missing-positive@101, python-swap-pairs@101, python-unique-only@101 |

## 1차 결과가 달라진 과제

| 모델 | 흐름 | 과제 |
|---|---|---|
| (모델 이름 무시) | off | java-evens-first@101, java-insert-position@101, java-max-adjacent-diff@101, java-most-frequent@101, java-rotate-left@101, java-second-largest@101, java-smallest-missing-positive@101, java-swap-pairs@101, java-unique-only@101, python-evens-first@101, python-majority-value@101, python-rotate-left@101, python-smallest-missing-positive@101, python-swap-pairs@101, python-unique-only@101 |
