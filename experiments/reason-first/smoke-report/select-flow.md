# 후보 선택 흐름 대조

근거 없는 실행 36회. 온도 0.8. 커밋 da7baab. 폴더는 읽기만 했습니다.

## 흐름별

| 모델 | 흐름 | 실행 | 시드 | 최종 통과 평균 (시드별) | 1차 통과 | 통과한 시도 번호별 수 | 냈지만 비공개 실패 | 생성 중단된 후보 | 실행당 받은 답 평균 | 상태별 수 |
|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| gemma2:2b | select3 | 6 | 1 | 2.0 (2) | 1 | 1번째 1, 2번째 1 | 1 | 0 | 2.17 | FAIL_AFTER_RETRY 4, PASS_FIRST_TRY 1, PASS_SELECTED 1 |
| gemma2:2b | plan-select3 | 6 | 1 | 2.0 (2) | 2 | 1번째 2 | 1 | 0 | 2.0 | FAIL_AFTER_RETRY 4, PASS_FIRST_TRY 2 |
| llama3.2:3b | select3 | 6 | 1 | 2.0 (2) | 1 | 1번째 1, 3번째 1 | 1 | 0 | 2.17 | FAIL_AFTER_RETRY 2, PASS_FIRST_TRY 1, PASS_SELECTED 1, RULE_VIOLATION 2 |
| llama3.2:3b | plan-select3 | 6 | 1 | 3.0 (3) | 1 | 1번째 1, 2번째 1, 3번째 1 | 0 | 0 | 2.5 | FAIL_AFTER_RETRY 3, PASS_FIRST_TRY 1, PASS_SELECTED 2 |
| qwen2.5:3b | select3 | 6 | 1 | 3.0 (3) | 3 | 1번째 3 | 0 | 0 | 1.67 | FAIL_AFTER_RETRY 2, PASS_FIRST_TRY 3, RULE_VIOLATION 1 |
| qwen2.5:3b | plan-select3 | 6 | 1 | 4.0 (4) | 2 | 1번째 2, 2번째 1, 3번째 1 | 0 | 0 | 1.83 | FAIL_AFTER_RETRY 1, PASS_FIRST_TRY 2, PASS_SELECTED 2, RULE_VIOLATION 1 |

- "최종 통과 평균"은 시드별 통과 수(과제 수 기준)의 평균입니다.
- "냈지만 비공개 실패"는 마지막 답이 공개 사례를 모두 통과하고 비공개 사례에서 떨어진 실행입니다.
- "생성 중단된 후보"는 모델 서버가 반복 생성을 감지해 끊은 요청 수입니다. 후보 선택 흐름은 그 후보를 버리고 다음을 받고, 기존 흐름은 실행 전체가 ENV_UNVERIFIABLE로 끝나 짝에서 빠집니다.
- "실행당 받은 답 평균"은 판정된 실행의 시도 수 평균입니다. 흐름마다 모델 호출 수가 얼마나 다른지 보여 줍니다.

## 같은 과제·시드끼리

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 통과 | A만 통과 (문제 수) | B만 통과 (문제 수) | 시드별 통과 A : B |
|---|---|---|---:|---:|---|---|---|
| gemma2:2b | plan-select3 | select3 | 6 | 2 | 0 (0) | 0 (0) | 201 → 2 : 2 |
| llama3.2:3b | plan-select3 | select3 | 6 | 1 | 2 (2) | 1 (1) | 201 → 3 : 2 |
| qwen2.5:3b | plan-select3 | select3 | 6 | 3 | 1 (1) | 0 (0) | 201 → 4 : 3 |

## 1번째 답만 놓고 (같은 과제·시드끼리)

| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 1차 통과 | A만 1차 통과 | B만 1차 통과 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | plan-select3 | select3 | 6 | 1 | 1 | 0 |
| llama3.2:3b | plan-select3 | select3 | 6 | 0 | 1 | 1 |
| qwen2.5:3b | plan-select3 | select3 | 6 | 2 | 0 | 1 |

## 응답 쪽 기록

| 모델 | 흐름 | 길이 제한에 잘린 응답 | 응답 하나의 평균 출력 토큰 | 형식 오류가 난 답 | 말로 먼저로 기록된 실행 |
|---|---|---:|---:|---:|---:|
| gemma2:2b | select3 | 0 | 72.0 | 0 | 0 |
| gemma2:2b | plan-select3 | 0 | 96.7 | 0 | 6 |
| llama3.2:3b | select3 | 0 | 81.8 | 0 | 0 |
| llama3.2:3b | plan-select3 | 1 | 222.5 | 0 | 6 |
| qwen2.5:3b | select3 | 0 | 54.9 | 3 | 0 |
| qwen2.5:3b | plan-select3 | 0 | 110.8 | 0 | 6 |

- 출력 토큰은 모델 서버가 알려 준 수(eval_count)입니다. 이 값을 기록하기 전의 실행은 "-"입니다.
- Java와 Python 과제는 같은 문제를 공유합니다. 괄호 안은 문제 수(25개 기준)이고, 과제 수를 독립 표본으로 읽지 않습니다.
- 같은 시드라도 두 흐름의 1차 답은 같은 요청입니다(온도와 시드가 같음). 갈리는 것은 2번째 이후입니다.
