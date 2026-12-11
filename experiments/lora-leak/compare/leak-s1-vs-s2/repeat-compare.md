# 같은 조건 반복 대조 (A/A)

A: `experiments/lora-leak/eval/leak-s1` (기록 50, 중복 0)
B: `experiments/lora-leak/eval/leak-s2` (기록 50, 중복 0)

모델 이름을 무시하고 과제끼리 짝지었습니다. 양쪽은 서로 다른 모델이므로 반복 측정이 아닙니다.

## 실행 조건 대조

| 항목 | A | B |
|---|---|---|
| models | {"lora-leak-s1": "2951be25b4f4b3ca8cb6695641a04c0009d0173b9c3be946082e79f29c4c8443"} | {"lora-leak-s2": "8c34e1cbf1d1effe1ba52e64f5aac772465be7d69391588dd535b8a212fbea19"} |

조건이 다르므로 아래 차이는 반복 흔들림만으로 읽을 수 없습니다.

## 조건별 차이

| 모델 | 근거 | 흐름 | 양쪽 기록 | A만 | B만 | 1차 통과 A/B | 최종 통과 A/B | 1차 결과 다름 | 시도 결과열 다름 | 상태 다름 | A만 통과 | B만 통과 |
|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| (모델 이름 무시) | 없음 | off | 50 | 0 | 0 | 49 / 48 | 49 / 48 | 3 | 3 | 3 | 2 | 1 |

## 통과 여부가 갈린 과제

| 모델 | 흐름 | 쪽 | 과제 |
|---|---|---|---|
| (모델 이름 무시) | off | A만 통과 | java-smallest-missing-positive@101, python-smallest-missing-positive@101 |
| (모델 이름 무시) | off | B만 통과 | python-prefix-max@101 |

## 1차 결과가 달라진 과제

| 모델 | 흐름 | 과제 |
|---|---|---|
| (모델 이름 무시) | off | java-smallest-missing-positive@101, python-prefix-max@101, python-smallest-missing-positive@101 |
