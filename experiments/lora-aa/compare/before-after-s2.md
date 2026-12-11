# LoRA 학습 전후 비교

- 같은 과제·근거 조건·흐름·시드끼리 짝지었습니다. 짝 50개.
- 학습 전: `base`. 학습 후: `lora-fold<묶음>` 가운데 그 과제의 문제를 학습에서 뺀 묶음.

| 기준 | 학습 전 | 학습 후 | 학습 후에만 통과 | 학습 전에만 통과 | 부호 검정 p |
|---|---|---|---|---|---|
| 최종 통과 | 38/50 | 34/50 | 7 | 11 | 0.481 |
| 1차 통과 | 36/50 | 33/50 | 7 | 10 | 0.629 |
| 최종 통과 · java | 19/25 | 19/25 | 3 | 3 | |
| 최종 통과 · python | 19/25 | 15/25 | 4 | 8 | |

## 결과가 달라진 짝 (20개)

| 과제 | 근거 | 흐름 | 시드 | 학습 전 | 학습 후 | 학습 후 모델 |
|---|---|---|---|---|---|---|
| java-collapse-runs | 없음 | 기존 | 101 | 실패 | 1차 통과 | lora-fold4 |
| java-dedupe-first-occurrence | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold4 |
| java-evens-first | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold0 |
| java-insert-position | 없음 | 기존 | 101 | 실패 | 1차 통과 | lora-fold3 |
| java-rotate-left | 없음 | 기존 | 101 | 규칙 위반 | 실패 | lora-fold1 |
| java-second-largest | 없음 | 기존 | 101 | 실패 | 1차 통과 | lora-fold2 |
| java-unique-only | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold2 |
| python-evens-first | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold0 |
| python-has-pair-sum | 없음 | 기존 | 101 | 실패 | 수정 후 통과 | lora-fold0 |
| python-insert-position | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold3 |
| python-local-peaks | 없음 | 기존 | 101 | 수정 후 통과 | 1차 통과 | lora-fold0 |
| python-majority-value | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold1 |
| python-max-adjacent-diff | 없음 | 기존 | 101 | 실패 | 1차 통과 | lora-fold2 |
| python-most-frequent | 없음 | 기존 | 101 | 규칙 위반 | 1차 통과 | lora-fold3 |
| python-prefix-max | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold4 |
| python-running-sum | 없음 | 기존 | 101 | 실패 | 1차 통과 | lora-fold3 |
| python-second-largest | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold2 |
| python-smallest-missing-positive | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold1 |
| python-swap-pairs | 없음 | 기존 | 101 | 1차 통과 | 실패 | lora-fold1 |
| python-two-sum-indices | 없음 | 기존 | 101 | 수정 후 통과 | 실패 | lora-fold4 |

## 평가 실행과 어댑터 대조

- 짝에 들어간 학습 후 실행 50개: 모델 digest가 그 묶음의 어댑터 파일과 일치 50, 불일치 0, 확인 불가 0.
- 짝의 양쪽 실행 조건: 기록된 항목은 모두 같음
