# 같은 조건 반복 대조 (A/A)

A: `experiments/lora-aa/eval/base-1` (기록 50, 중복 0)
B: `experiments/lora-aa/eval/base-2` (기록 50, 중복 0)

## 실행 조건 대조

대조한 항목(commit, uncommittedChanges, models, ollamaVersion, temperature, runtime, seeds, freshModel, selfCheckFixes, tasksDir, taskDigests, policyVersion)이 모두 같음.

## 조건별 차이

| 모델 | 근거 | 흐름 | 양쪽 기록 | A만 | B만 | 1차 통과 A/B | 최종 통과 A/B | 1차 결과 다름 | 시도 결과열 다름 | 상태 다름 | A만 통과 | B만 통과 |
|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| base | 없음 | off | 50 | 0 | 0 | 36 / 36 | 38 / 38 | 0 | 0 | 0 | 0 | 0 |

## 통과 여부가 갈린 과제

없음.

## 1차 결과가 달라진 과제

없음.
